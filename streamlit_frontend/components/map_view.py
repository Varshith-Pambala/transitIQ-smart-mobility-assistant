"""Interactive OpenStreetMap + Folium map component with route, station/stop, traffic, and click-pick support."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple
import folium
from streamlit_folium import st_folium

MODE_COLORS = {
    "metro": "#D32F2F",
    "bus": "#24765A",
    "bike": "#123B32",
    "combined": "#7C3AED",
}


def render_route_map(
    geometry: Optional[List[List[float]]] = None,
    waypoints: Optional[List[Dict[str, Any]]] = None,
    start_marker: Optional[Dict[str, Any]] = None,
    end_marker: Optional[Dict[str, Any]] = None,
    transport_type: str = "bike",
    traffic: Optional[Dict[str, Any]] = None,
    show_traffic: bool = False,
    traffic_filter: str = "all",
    height: int = 440,
    key: str = "transitiq_map",
) -> Optional[Tuple[float, float]]:
    """
    Render an interactive OpenStreetMap map via Folium & streamlit-folium.
    Returns (lat, lng) if the user clicks on the map, else None.
    """
    geometry = geometry or []
    waypoints = waypoints or []
    center = [17.4375, 78.4483]  # Ameerpet, Hyderabad default center

    points_for_bounds: List[List[float]] = []
    if geometry:
        points_for_bounds.extend(geometry)
    if start_marker and start_marker.get("lat") is not None and start_marker.get("lng") is not None:
        points_for_bounds.append([float(start_marker["lat"]), float(start_marker["lng"])])
    if end_marker and end_marker.get("lat") is not None and end_marker.get("lng") is not None:
        points_for_bounds.append([float(end_marker["lat"]), float(end_marker["lng"])])
    if not points_for_bounds and waypoints:
        points_for_bounds.extend([[float(w["lat"]), float(w["lng"])] for w in waypoints])

    if points_for_bounds:
        center = points_for_bounds[len(points_for_bounds) // 2]

    fmap = folium.Map(location=center, zoom_start=12, tiles="OpenStreetMap", control_scale=True)

    # Draw traffic segments if toggled on, else draw standard route polyline
    if show_traffic and traffic and traffic.get("segments"):
        segments = traffic["segments"]
        if traffic_filter == "low":
            segments = [s for s in segments if s.get("level") == "low"]
        elif traffic_filter == "heavy":
            segments = [s for s in segments if s.get("level") in ("heavy", "severe")]
        for seg in segments:
            coords = seg.get("coordinates") or []
            if len(coords) >= 2:
                folium.PolyLine(
                    locations=coords,
                    color=seg.get("color", "#64748B"),
                    weight=6,
                    opacity=0.9,
                    tooltip=f"Traffic: {seg.get('level', 'unavailable')}",
                ).add_to(fmap)
    elif len(geometry) >= 2:
        folium.PolyLine(
            locations=geometry,
            color=MODE_COLORS.get(transport_type, "#123B32"),
            weight=5,
            opacity=0.9,
        ).add_to(fmap)

    # Start / End markers
    if start_marker and start_marker.get("lat") is not None and start_marker.get("lng") is not None:
        folium.Marker(
            location=[float(start_marker["lat"]), float(start_marker["lng"])],
            popup=f"Start: {start_marker.get('name', 'Start')}",
            tooltip=f"A · {start_marker.get('name', 'Start')}",
            icon=folium.Icon(color="darkgreen", icon="play", prefix="fa"),
        ).add_to(fmap)

    if end_marker and end_marker.get("lat") is not None and end_marker.get("lng") is not None:
        folium.Marker(
            location=[float(end_marker["lat"]), float(end_marker["lng"])],
            popup=f"Destination: {end_marker.get('name', 'Destination')}",
            tooltip=f"B · {end_marker.get('name', 'Destination')}",
            icon=folium.Icon(color="red", icon="flag", prefix="fa"),
        ).add_to(fmap)

    # Station / Bus Stop / Interchange markers
    for wp in waypoints:
        kind = wp.get("kind", "stop")
        if kind == "start" and start_marker and start_marker.get("lat") is not None:
            continue
        if kind == "end" and end_marker and end_marker.get("lat") is not None:
            continue
        lat, lng = float(wp["lat"]), float(wp["lng"])
        dot_color = (
            "#F59E0B"
            if kind == "interchange"
            else (wp.get("line_color") or MODE_COLORS.get(transport_type, "#24765A"))
        )
        folium.CircleMarker(
            location=[lat, lng],
            radius=6 if kind == "interchange" else 4,
            color="#FFFFFF",
            weight=1.5,
            fill=True,
            fill_color=dot_color,
            fill_opacity=0.95,
            tooltip=f"{wp.get('name', 'Stop')} ({kind})",
        ).add_to(fmap)

    if len(points_for_bounds) >= 2:
        fmap.fit_bounds(points_for_bounds, padding=(28, 28))

    map_state = st_folium(
        fmap,
        height=height,
        use_container_width=True,
        returned_objects=["last_clicked"],
        key=key,
    )

    clicked = (map_state or {}).get("last_clicked")
    if clicked and "lat" in clicked and "lng" in clicked:
        return round(float(clicked["lat"]), 6), round(float(clicked["lng"]), 6)
    return None
