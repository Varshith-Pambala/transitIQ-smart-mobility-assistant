import json
from collections import deque
from typing import Dict, List, Optional, Tuple
from sqlalchemy.orm import Session

from app.models.models import Location, MetroStation, TransportRoute
from app.schemas.schemas import RouteOptionOut, RoutePoint
from app.services.bike_service import calculate_bike_metrics
from app.utils.geo import fetch_osrm_road_route, haversine_km


def normalize_name(name: str) -> str:
    return name.strip().lower()


def resolve_location(db: Session, query: str) -> Optional[Location]:
    """Find a location by exact or partial match."""
    q = query.strip()
    exact = db.query(Location).filter(Location.name.ilike(q)).first()
    if exact:
        return exact
    return db.query(Location).filter(Location.name.ilike(f"%{q}%")).first()


def _station_canonical_key(station_name: str) -> str:
    """Group interchange stations across lines under a canonical hub name."""
    n = station_name.strip().lower()
    if "ameerpet" in n:
        return "ameerpet"
    if "parade ground" in n:
        return "parade ground"
    if "mg bus station" in n or "mgbs" in n:
        return "mg bus station (mgbs)"
    if "sultan bazar" in n:
        return "sultan bazar"
    if "secunderabad" in n:
        return "secunderabad"
    return n


def _estimate_metro_fare(stations_count: int) -> float:
    """Approximate Hyderabad Metro Rail distance/station-slab fare estimate (INR)."""
    if stations_count <= 2:
        return 10.0
    if stations_count <= 4:
        return 15.0
    if stations_count <= 6:
        return 25.0
    if stations_count <= 9:
        return 35.0
    if stations_count <= 12:
        return 45.0
    if stations_count <= 16:
        return 55.0
    return 60.0


def find_metro_option(
    db: Session,
    source_loc: Location,
    dest_loc: Location,
) -> Optional[RouteOptionOut]:
    """Compute a curated Hyderabad Metro Rail route using BFS over seeded stations & interchanges."""
    if not (source_loc.is_metro_available and dest_loc.is_metro_available):
        return None
    if source_loc.city != "Hyderabad" or dest_loc.city != "Hyderabad":
        return None

    stations: List[MetroStation] = (
        db.query(MetroStation)
        .order_by(MetroStation.line_name, MetroStation.sequence_order)
        .all()
    )
    if not stations:
        return None

    # Find stations matching source and destination
    by_line: Dict[str, List[MetroStation]] = {}
    for st in stations:
        by_line.setdefault(st.line_name, []).append(st)

    # Build adjacency graph keyed by station.id
    adj: Dict[int, List[Tuple[int, str]]] = {st.id: [] for st in stations}
    key_groups: Dict[str, List[MetroStation]] = {}
    for st in stations:
        key_groups.setdefault(_station_canonical_key(st.name), []).append(st)

    for line_name, line_stations in by_line.items():
        for i in range(len(line_stations) - 1):
            a, b = line_stations[i], line_stations[i + 1]
            adj[a.id].append((b.id, "ride"))
            adj[b.id].append((a.id, "ride"))

    # Add interchange edges
    for group in key_groups.values():
        if len(group) > 1:
            for i in range(len(group)):
                for j in range(len(group)):
                    if i != j:
                        adj[group[i].id].append((group[j].id, "transfer"))

    station_by_id = {st.id: st for st in stations}

    def match_stations(loc: Location) -> List[MetroStation]:
        matches = [st for st in stations if st.location_id == loc.id]
        if matches:
            return matches
        lname = normalize_name(loc.name)
        return [st for st in stations if lname in normalize_name(st.name) or normalize_name(st.name) in lname]

    start_nodes = match_stations(source_loc)
    end_ids = {st.id for st in match_stations(dest_loc)}
    if not start_nodes or not end_ids:
        return None

    # BFS for fewest hops (prioritize same-line start if possible)
    queue = deque()
    visited = set()
    parent: Dict[int, Optional[int]] = {}
    edge_kind: Dict[int, str] = {}

    for s in start_nodes:
        queue.append(s.id)
        visited.add(s.id)
        parent[s.id] = None

    found_end: Optional[int] = None
    while queue:
        curr = queue.popleft()
        if curr in end_ids:
            found_end = curr
            break
        for nxt, kind in adj.get(curr, []):
            if nxt not in visited:
                visited.add(nxt)
                parent[nxt] = curr
                edge_kind[nxt] = kind
                queue.append(nxt)

    if found_end is None:
        return None

    path_ids: List[int] = []
    cur: Optional[int] = found_end
    while cur is not None:
        path_ids.append(cur)
        cur = parent.get(cur)
    path_ids.reverse()

    path_stations = [station_by_id[sid] for sid in path_ids]
    # Remove redundant leading/trailing interchange hops at start or end
    while len(path_stations) > 1 and _station_canonical_key(path_stations[0].name) == _station_canonical_key(path_stations[1].name):
        path_stations.pop(0)
    while len(path_stations) > 1 and _station_canonical_key(path_stations[-1].name) == _station_canonical_key(path_stations[-2].name):
        path_stations.pop()

    # Count line transfers & compute distance along stations
    transfers = 0
    lines_used = [path_stations[0].line_name]
    interchange_names: List[str] = []
    total_dist = 0.0
    for i in range(1, len(path_stations)):
        prev_st = path_stations[i - 1]
        curr_st = path_stations[i]
        if curr_st.line_name != prev_st.line_name:
            transfers += 1
            lines_used.append(curr_st.line_name)
            interchange_names.append(curr_st.name.replace(" (Blue)", "").replace(" (Green)", ""))
        else:
            seg = haversine_km(prev_st.latitude, prev_st.longitude, curr_st.latitude, curr_st.longitude)
            total_dist += max(0.9, seg * 1.12)

    total_dist = round(max(1.2, total_dist), 2)
    ride_stops = max(1, len(path_stations) - 1 - transfers)
    est_duration = max(6, ride_stops * 3 + transfers * 6 + 4)
    est_fare = _estimate_metro_fare(ride_stops)

    instructions = [
        f"Board Hyderabad Metro ({lines_used[0]}) at {path_stations[0].name}."
    ]
    if transfers > 0:
        for idx, ic in enumerate(interchange_names):
            next_line = lines_used[idx + 1] if idx + 1 < len(lines_used) else "connecting line"
            instructions.append(f"Interchange at {ic} Station to {next_line}.")
    instructions.append(
        f"Alight at {path_stations[-1].name} ({ride_stops} station hops, estimated travel time ~{est_duration} min)."
    )

    waypoints: List[RoutePoint] = []
    geometry: List[List[float]] = []
    for idx, st in enumerate(path_stations):
        kind = "start" if idx == 0 else ("end" if idx == len(path_stations) - 1 else ("interchange" if st.is_interchange else "metro"))
        waypoints.append(RoutePoint(name=st.name, lat=st.latitude, lng=st.longitude, kind=kind))
        geometry.append([st.latitude, st.longitude])

    return RouteOptionOut(
        transport_type="metro",
        route_title=f"Hyderabad Metro ({' -> '.join(lines_used)})",
        route_subtitle=f"{path_stations[0].name} to {path_stations[-1].name} ({ride_stops} stops)",
        distance_km=total_dist,
        distance_source="curated_metro_dataset",
        distance_note="Curated Hyderabad Metro station-network estimate; actual schedules & fares may vary.",
        estimated_duration_min=est_duration,
        estimated_cost_inr=est_fare,
        cost_label=f"₹{est_fare:.0f} (est. Metro fare)",
        transfers=transfers,
        is_estimate=True,
        instructions=instructions,
        waypoints=waypoints,
        route_geometry=geometry,
    )


def _extract_bus_segment(route: TransportRoute, src_name: str, dst_name: str) -> Optional[dict]:
    stops = json.loads(route.stops_json)
    names = [normalize_name(s["name"]) for s in stops]
    s_key = normalize_name(src_name)
    d_key = normalize_name(dst_name)

    if s_key not in names or d_key not in names:
        return None
    i_src = names.index(s_key)
    i_dst = names.index(d_key)
    if i_src == i_dst:
        return None

    segment = stops[i_src : i_dst + 1] if i_src < i_dst else list(reversed(stops[i_dst : i_src + 1]))
    ratio = len(segment) / max(1, len(stops))
    seg_dist = 0.0
    for i in range(1, len(segment)):
        seg_dist += max(
            1.0,
            haversine_km(segment[i - 1]["lat"], segment[i - 1]["lng"], segment[i]["lat"], segment[i]["lng"]) * 1.22,
        )
    seg_dist = round(max(1.5, seg_dist), 2)
    seg_dur = max(10, round(route.estimated_duration_min * max(0.25, ratio)))
    seg_fare = round(max(15.0, route.estimated_fare_inr * max(0.35, ratio)), 0)
    return {
        "route": route,
        "segment": segment,
        "distance_km": seg_dist,
        "duration_min": seg_dur,
        "fare_inr": seg_fare,
    }


def find_bus_option(
    db: Session,
    source_loc: Location,
    dest_loc: Location,
) -> Optional[RouteOptionOut]:
    """Find a direct or 1-transfer curated TSRTC/APSRTC bus route."""
    bus_routes: List[TransportRoute] = (
        db.query(TransportRoute).filter(TransportRoute.transport_type == "bus").all()
    )
    if not bus_routes:
        return None

    # 1. Direct bus route check
    best_direct = None
    for route in bus_routes:
        seg = _extract_bus_segment(route, source_loc.name, dest_loc.name)
        if seg and (best_direct is None or seg["distance_km"] < best_direct["distance_km"]):
            best_direct = seg

    if best_direct:
        r = best_direct["route"]
        segs = best_direct["segment"]
        waypoints = [
            RoutePoint(
                name=s["name"],
                lat=s["lat"],
                lng=s["lng"],
                kind="start" if i == 0 else ("end" if i == len(segs) - 1 else "bus"),
            )
            for i, s in enumerate(segs)
        ]
        geometry = [[s["lat"], s["lng"]] for s in segs]
        instructions = [
            f"Board {r.route_code} ({r.route_name}) from {source_loc.name} bus stop.",
            f"Travel through {len(segs)} curated corridor stops ({best_direct['distance_km']} km est.).",
            f"Alight at {dest_loc.name}. {r.frequency_note or ''}".strip(),
        ]
        return RouteOptionOut(
            transport_type="bus",
            route_title=f"TSRTC / RTC Bus {r.route_code}",
            route_subtitle=r.route_name,
            distance_km=best_direct["distance_km"],
            distance_source="curated_bus_dataset",
            distance_note="Curated RTC route estimate (not live bus arrival tracking).",
            estimated_duration_min=best_direct["duration_min"],
            estimated_cost_inr=best_direct["fare_inr"],
            cost_label=f"₹{best_direct['fare_inr']:.0f} (est. Bus fare)",
            transfers=0,
            is_estimate=True,
            instructions=instructions,
            waypoints=waypoints,
            route_geometry=geometry,
        )

    # 2. One-transfer bus route check via shared stop
    routes_with_src = []
    routes_with_dst = []
    for route in bus_routes:
        stops = json.loads(route.stops_json)
        stop_names = [s["name"] for s in stops]
        if any(normalize_name(n) == normalize_name(source_loc.name) for n in stop_names):
            routes_with_src.append((route, stops))
        if any(normalize_name(n) == normalize_name(dest_loc.name) for n in stop_names):
            routes_with_dst.append((route, stops))

    best_transfer = None
    for r1, stops1 in routes_with_src:
        names1 = {s["name"] for s in stops1}
        for r2, stops2 in routes_with_dst:
            if r1.id == r2.id:
                continue
            common = [s["name"] for s in stops2 if s["name"] in names1]
            for hub in common:
                if normalize_name(hub) in (normalize_name(source_loc.name), normalize_name(dest_loc.name)):
                    continue
                seg1 = _extract_bus_segment(r1, source_loc.name, hub)
                seg2 = _extract_bus_segment(r2, hub, dest_loc.name)
                if seg1 and seg2:
                    total_d = round(seg1["distance_km"] + seg2["distance_km"], 2)
                    if best_transfer is None or total_d < best_transfer["total_dist"]:
                        best_transfer = {
                            "seg1": seg1,
                            "seg2": seg2,
                            "hub": hub,
                            "total_dist": total_d,
                        }

    if best_transfer:
        s1, s2, hub = best_transfer["seg1"], best_transfer["seg2"], best_transfer["hub"]
        combined_stops = s1["segment"] + s2["segment"][1:]
        waypoints = [
            RoutePoint(
                name=s["name"],
                lat=s["lat"],
                lng=s["lng"],
                kind=(
                    "start"
                    if i == 0
                    else ("end" if i == len(combined_stops) - 1 else ("interchange" if s["name"] == hub else "bus"))
                ),
            )
            for i, s in enumerate(combined_stops)
        ]
        geometry = [[s["lat"], s["lng"]] for s in combined_stops]
        total_dur = s1["duration_min"] + s2["duration_min"] + 10
        total_fare = s1["fare_inr"] + s2["fare_inr"]
        instructions = [
            f"Board Bus {s1['route'].route_code} at {source_loc.name} towards {hub}.",
            f"Transfer at {hub} Bus Hub to Bus {s2['route'].route_code}.",
            f"Alight at {dest_loc.name} (estimated 1 transfer, ~{total_dur} min).",
        ]
        return RouteOptionOut(
            transport_type="bus",
            route_title=f"Bus {s1['route'].route_code} + {s2['route'].route_code}",
            route_subtitle=f"1 transfer via {hub}",
            distance_km=best_transfer["total_dist"],
            distance_source="curated_bus_dataset",
            distance_note="Curated 1-transfer RTC corridor estimate (not live bus tracking).",
            estimated_duration_min=total_dur,
            estimated_cost_inr=total_fare,
            cost_label=f"₹{total_fare:.0f} (est. combined Bus fare)",
            transfers=1,
            is_estimate=True,
            instructions=instructions,
            waypoints=waypoints,
            route_geometry=geometry,
        )

    return None


def find_combined_bus_metro_option(
    db: Session,
    source_loc: Location,
    dest_loc: Location,
) -> Optional[RouteOptionOut]:
    """
    Build a combined Bus + Metro option when one endpoint lacks direct Metro access
    (e.g., Gachibowli / Kondapur / Mehdipatnam / Patancheru -> Metro hub -> destination).
    """
    if source_loc.city != "Hyderabad" or dest_loc.city != "Hyderabad":
        return None
    if source_loc.is_metro_available and dest_loc.is_metro_available:
        return None
    if not source_loc.is_metro_available and not dest_loc.is_metro_available:
        return None

    metro_hubs = (
        db.query(Location)
        .filter(Location.city == "Hyderabad", Location.is_metro_available.is_(True))
        .all()
    )
    if not metro_hubs:
        return None

    non_metro_loc = dest_loc if source_loc.is_metro_available else source_loc
    # Find nearest metro hub that also has a curated bus connection to non_metro_loc
    candidates = sorted(
        metro_hubs,
        key=lambda h: haversine_km(non_metro_loc.latitude, non_metro_loc.longitude, h.latitude, h.longitude),
    )[:5]

    for hub in candidates:
        if source_loc.is_metro_available:
            metro_leg = find_metro_option(db, source_loc, hub)
            bus_leg = find_bus_option(db, hub, dest_loc)
        else:
            bus_leg = find_bus_option(db, source_loc, hub)
            metro_leg = find_metro_option(db, hub, dest_loc)

        if metro_leg and bus_leg:
            first, second = (metro_leg, bus_leg) if source_loc.is_metro_available else (bus_leg, metro_leg)
            total_dist = round(first.distance_km + second.distance_km, 2)
            total_dur = first.estimated_duration_min + second.estimated_duration_min + 8
            total_cost = round(first.estimated_cost_inr + second.estimated_cost_inr, 2)
            transfers = first.transfers + second.transfers + 1
            waypoints = first.waypoints + [
                RoutePoint(name=w.name, lat=w.lat, lng=w.lng, kind=w.kind) for w in second.waypoints[1:]
            ]
            geometry = first.route_geometry + second.route_geometry[1:]
            instructions = [
                *first.instructions,
                f"Transfer at {hub.name} between {first.transport_type.title()} and {second.transport_type.title()}.",
                *second.instructions,
            ]
            return RouteOptionOut(
                transport_type="combined",
                route_title=f"Combined Metro + Bus (via {hub.name})",
                route_subtitle=f"{source_loc.name} -> {hub.name} -> {dest_loc.name}",
                distance_km=total_dist,
                distance_source="curated_multimodal_dataset",
                distance_note="Combined curated Metro + TSRTC bus estimate.",
                estimated_duration_min=total_dur,
                estimated_cost_inr=total_cost,
                cost_label=f"₹{total_cost:.0f} (est. Metro + Bus)",
                transfers=transfers,
                is_estimate=True,
                instructions=instructions,
                waypoints=waypoints,
                route_geometry=geometry,
            )

    return None


async def build_bike_option(
    source_loc: Location,
    dest_loc: Location,
    bike_model_name: str,
    mileage_kmpl: float,
    petrol_price_per_litre: float,
    petrol_source_label: str,
    is_round_trip: bool = False,
) -> RouteOptionOut:
    """Calculate road route & petrol expense for a personal bike journey."""
    road_km, osrm_min, geometry, dist_source, warning = await fetch_osrm_road_route(
        source_loc.latitude,
        source_loc.longitude,
        dest_loc.latitude,
        dest_loc.longitude,
    )
    dist_km = road_km or 1.0
    metrics = calculate_bike_metrics(
        distance_km=dist_km,
        mileage_kmpl=mileage_kmpl,
        petrol_price_per_litre=petrol_price_per_litre,
        is_round_trip=is_round_trip,
    )
    active_dur = (osrm_min or 15) * (2 if is_round_trip else 1)

    instructions = [
        f"Start riding {bike_model_name} from {source_loc.name} towards {dest_loc.name}.",
        f"Road distance: {metrics['one_way_distance_km']} km one-way ({'round-trip ' + str(metrics['round_trip_distance_km']) + ' km' if is_round_trip else 'one-way'}).",
        f"Estimated fuel: {metrics['active_fuel_litres']} L at {mileage_kmpl} km/L (₹{petrol_price_per_litre:.2f}/L — {petrol_source_label}).",
    ]
    if warning:
        instructions.append(warning)

    waypoints = [
        RoutePoint(name=source_loc.name, lat=source_loc.latitude, lng=source_loc.longitude, kind="start"),
        RoutePoint(name=dest_loc.name, lat=dest_loc.latitude, lng=dest_loc.longitude, kind="end"),
    ]

    return RouteOptionOut(
        transport_type="bike",
        route_title=f"Personal Bike ({bike_model_name})",
        route_subtitle=f"{'Round-trip' if is_round_trip else 'One-way'} road route via OSRM",
        distance_km=float(metrics["active_distance_km"]),
        distance_source=dist_source,
        distance_note=warning or "Road distance from OSRM routing service; fuel & time are estimates.",
        estimated_duration_min=active_dur,
        estimated_cost_inr=float(metrics["active_cost_inr"]),
        cost_label=f"₹{metrics['active_cost_inr']:.2f} ({metrics['active_fuel_litres']:.2f} L petrol)",
        transfers=0,
        is_estimate=True,
        instructions=instructions,
        waypoints=waypoints,
        route_geometry=geometry,
        bike_details={
            "bike_model_name": bike_model_name,
            "mileage_kmpl": mileage_kmpl,
            "petrol_price_per_litre": petrol_price_per_litre,
            "petrol_source_label": petrol_source_label,
            **metrics,
        },
    )
