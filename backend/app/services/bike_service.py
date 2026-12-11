from typing import Dict


def calculate_bike_metrics(
    distance_km: float,
    mileage_kmpl: float,
    petrol_price_per_litre: float,
    is_round_trip: bool = False,
) -> Dict[str, float | int | bool]:
    """
    Core reusable bike fuel & petrol expense calculation formulas:
    - Fuel required = Distance in KM / Mileage in KM per litre
    - Petrol expense = Fuel required * Petrol price per litre
    - Round-trip distance = One-way distance * 2
    """
    if distance_km <= 0:
        raise ValueError("Distance must be greater than 0 km.")
    if mileage_kmpl <= 0:
        raise ValueError("Mileage must be greater than 0 km/litre.")
    if petrol_price_per_litre <= 0:
        raise ValueError("Petrol price must be greater than 0.")

    one_way_dist = round(distance_km, 2)
    round_trip_dist = round(one_way_dist * 2, 2)

    one_way_fuel = round(one_way_dist / mileage_kmpl, 3)
    round_trip_fuel = round(round_trip_dist / mileage_kmpl, 3)

    one_way_cost = round(one_way_fuel * petrol_price_per_litre, 2)
    round_trip_cost = round(round_trip_fuel * petrol_price_per_litre, 2)

    active_dist = round_trip_dist if is_round_trip else one_way_dist
    active_fuel = round_trip_fuel if is_round_trip else one_way_fuel
    active_cost = round_trip_cost if is_round_trip else one_way_cost

    return {
        "one_way_distance_km": one_way_dist,
        "round_trip_distance_km": round_trip_dist,
        "active_distance_km": active_dist,
        "is_round_trip": is_round_trip,
        "one_way_fuel_litres": one_way_fuel,
        "round_trip_fuel_litres": round_trip_fuel,
        "active_fuel_litres": active_fuel,
        "one_way_cost_inr": one_way_cost,
        "round_trip_cost_inr": round_trip_cost,
        "active_cost_inr": active_cost,
    }
