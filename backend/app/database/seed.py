import json
from datetime import date
from sqlalchemy.orm import Session

from app.models.models import (
    BikeModel,
    BusStop,
    Location,
    MetroStation,
    PetrolPrice,
    TransportRoute,
)


LOCATIONS_SEED = [
    # Hyderabad Hubs
    ("Miyapur", "Hyderabad", "Telangana", "metro_hub", 17.4968, 78.3568, True, True),
    ("Kukatpally", "Hyderabad", "Telangana", "metro_hub", 17.4849, 78.4138, True, True),
    ("KPHB Colony", "Hyderabad", "Telangana", "metro_hub", 17.4938, 78.4017, True, True),
    ("Balanagar", "Hyderabad", "Telangana", "metro_hub", 17.4694, 78.4316, True, True),
    ("Erragadda", "Hyderabad", "Telangana", "metro_hub", 17.4526, 78.4368, True, True),
    ("SR Nagar", "Hyderabad", "Telangana", "metro_hub", 17.4418, 78.4426, True, True),
    ("Ameerpet", "Hyderabad", "Telangana", "interchange_hub", 17.4375, 78.4483, True, True),
    ("Panjagutta", "Hyderabad", "Telangana", "metro_hub", 17.4257, 78.4508, True, True),
    ("Khairatabad", "Hyderabad", "Telangana", "metro_hub", 17.4106, 78.4608, True, True),
    ("Lakdikapul", "Hyderabad", "Telangana", "metro_hub", 17.4036, 78.4633, True, True),
    ("Nampally", "Hyderabad", "Telangana", "metro_hub", 17.3921, 78.4682, True, True),
    ("MG Bus Station (MGBS)", "Hyderabad", "Telangana", "interchange_hub", 17.3782, 78.4807, True, True),
    ("Dilsukhnagar", "Hyderabad", "Telangana", "metro_hub", 17.3688, 78.5247, True, True),
    ("LB Nagar", "Hyderabad", "Telangana", "metro_hub", 17.3457, 78.5522, True, True),
    ("Nagole", "Hyderabad", "Telangana", "metro_hub", 17.3908, 78.5594, True, True),
    ("Uppal", "Hyderabad", "Telangana", "metro_hub", 17.4009, 78.5600, True, True),
    ("Habsiguda", "Hyderabad", "Telangana", "metro_hub", 17.4201, 78.5403, True, True),
    ("Tarnaka", "Hyderabad", "Telangana", "metro_hub", 17.4279, 78.5313, True, True),
    ("Secunderabad", "Hyderabad", "Telangana", "transit_hub", 17.4344, 78.5013, True, True),
    ("Parade Ground", "Hyderabad", "Telangana", "interchange_hub", 17.4426, 78.4978, True, True),
    ("Paradise", "Hyderabad", "Telangana", "metro_hub", 17.4435, 78.4871, True, True),
    ("Begumpet", "Hyderabad", "Telangana", "metro_hub", 17.4375, 78.4597, True, True),
    ("Madhura Nagar", "Hyderabad", "Telangana", "metro_hub", 17.4375, 78.4345, True, True),
    ("Jubilee Hills Check Post", "Hyderabad", "Telangana", "metro_hub", 17.4288, 78.4126, True, True),
    ("Madhapur", "Hyderabad", "Telangana", "metro_hub", 17.4372, 78.3982, True, True),
    ("Durgam Cheruvu", "Hyderabad", "Telangana", "metro_hub", 17.4428, 78.3877, True, True),
    ("HITEC City", "Hyderabad", "Telangana", "tech_hub", 17.4435, 78.3772, True, True),
    ("Raidurg", "Hyderabad", "Telangana", "metro_hub", 17.4422, 78.3716, True, True),
    ("Gachibowli", "Hyderabad", "Telangana", "tech_hub", 17.4401, 78.3489, False, True),
    ("Kondapur", "Hyderabad", "Telangana", "tech_hub", 17.4622, 78.3568, False, True),
    ("Banjara Hills", "Hyderabad", "Telangana", "commercial_hub", 17.4156, 78.4347, False, True),
    ("Mehdipatnam", "Hyderabad", "Telangana", "bus_hub", 17.3958, 78.4312, False, True),
    ("Koti", "Hyderabad", "Telangana", "bus_hub", 17.3850, 78.4867, True, True),
    ("Charminar", "Hyderabad", "Telangana", "heritage_hub", 17.3616, 78.4747, False, True),
    ("Patancheru", "Hyderabad", "Telangana", "industrial_hub", 17.5287, 78.2643, False, True),
    # Telangana Cities
    ("Warangal", "Warangal", "Telangana", "city", 17.9689, 79.5941, False, True),
    ("Hanamkonda", "Hanamkonda", "Telangana", "city", 18.0072, 79.5584, False, True),
    ("Karimnagar", "Karimnagar", "Telangana", "city", 18.4386, 79.1288, False, True),
    ("Nizamabad", "Nizamabad", "Telangana", "city", 18.6725, 78.0941, False, True),
    ("Khammam", "Khammam", "Telangana", "city", 17.2473, 80.1514, False, True),
    ("Nalgonda", "Nalgonda", "Telangana", "city", 17.0575, 79.2684, False, True),
    ("Mahbubnagar", "Mahbubnagar", "Telangana", "city", 16.7488, 78.0035, False, True),
    ("Sangareddy", "Sangareddy", "Telangana", "city", 17.6140, 78.0816, False, True),
    # Andhra Pradesh Cities
    ("Vijayawada", "Vijayawada", "Andhra Pradesh", "city", 16.5062, 80.6480, False, True),
    ("Visakhapatnam", "Visakhapatnam", "Andhra Pradesh", "city", 17.6868, 83.2185, False, True),
    ("Tirupati", "Tirupati", "Andhra Pradesh", "city", 13.6288, 79.4192, False, True),
    ("Guntur", "Guntur", "Andhra Pradesh", "city", 16.3067, 80.4365, False, True),
    ("Rajahmundry", "Rajahmundry", "Andhra Pradesh", "city", 17.0005, 81.8040, False, True),
    ("Nellore", "Nellore", "Andhra Pradesh", "city", 14.4426, 79.9865, False, True),
    ("Kurnool", "Kurnool", "Andhra Pradesh", "city", 15.8281, 78.0373, False, True),
    ("Kakinada", "Kakinada", "Andhra Pradesh", "city", 16.9891, 82.2475, False, True),
    ("Anantapur", "Anantapur", "Andhra Pradesh", "city", 14.6819, 77.6006, False, True),
]

# Key Hyderabad Metro Rail Stations across Red, Blue, and Green lines
METRO_STATIONS_SEED = [
    # Red Line (Miyapur -> LB Nagar)
    ("Miyapur", "RD01", "Red Line", "#D32F2F", 1, False, None, 17.4968, 78.3568),
    ("JNTU College", "RD02", "Red Line", "#D32F2F", 2, False, None, 17.4986, 78.3887),
    ("KPHB Colony", "RD03", "Red Line", "#D32F2F", 3, False, None, 17.4938, 78.4017),
    ("Kukatpally", "RD04", "Red Line", "#D32F2F", 4, False, None, 17.4849, 78.4138),
    ("Balanagar", "RD05", "Red Line", "#D32F2F", 5, False, None, 17.4694, 78.4316),
    ("Moosapet", "RD06", "Red Line", "#D32F2F", 6, False, None, 17.4614, 78.4352),
    ("Erragadda", "RD08", "Red Line", "#D32F2F", 7, False, None, 17.4526, 78.4368),
    ("SR Nagar", "RD10", "Red Line", "#D32F2F", 8, False, None, 17.4418, 78.4426),
    ("Ameerpet", "RD11", "Red Line", "#D32F2F", 9, True, "Red Line,Blue Line", 17.4375, 78.4483),
    ("Panjagutta", "RD12", "Red Line", "#D32F2F", 10, False, None, 17.4257, 78.4508),
    ("Khairatabad", "RD14", "Red Line", "#D32F2F", 11, False, None, 17.4106, 78.4608),
    ("Lakdikapul", "RD15", "Red Line", "#D32F2F", 12, False, None, 17.4036, 78.4633),
    ("Nampally", "RD17", "Red Line", "#D32F2F", 13, False, None, 17.3921, 78.4682),
    ("Sultan Bazar", "RD20", "Red Line", "#D32F2F", 14, False, None, 17.3850, 78.4867),
    ("MG Bus Station (MGBS)", "RD21", "Red Line", "#D32F2F", 15, True, "Red Line,Green Line", 17.3782, 78.4807),
    ("Dilsukhnagar", "RD24", "Red Line", "#D32F2F", 16, False, None, 17.3688, 78.5247),
    ("Victoria Memorial", "RD26", "Red Line", "#D32F2F", 17, False, None, 17.3547, 78.5449),
    ("LB Nagar", "RD27", "Red Line", "#D32F2F", 18, False, None, 17.3457, 78.5522),

    # Blue Line (Nagole -> Raidurg)
    ("Nagole", "BL01", "Blue Line", "#1976D2", 1, False, None, 17.3908, 78.5594),
    ("Uppal", "BL02", "Blue Line", "#1976D2", 2, False, None, 17.4009, 78.5600),
    ("Habsiguda", "BL05", "Blue Line", "#1976D2", 3, False, None, 17.4201, 78.5403),
    ("Tarnaka", "BL06", "Blue Line", "#1976D2", 4, False, None, 17.4279, 78.5313),
    ("Secunderabad East", "BL08", "Blue Line", "#1976D2", 5, False, None, 17.4344, 78.5013),
    ("Parade Ground", "BL09", "Blue Line", "#1976D2", 6, True, "Blue Line,Green Line", 17.4426, 78.4978),
    ("Paradise", "BL10", "Blue Line", "#1976D2", 7, False, None, 17.4435, 78.4871),
    ("Rasoolpura", "BL11", "Blue Line", "#1976D2", 8, False, None, 17.4431, 78.4767),
    ("Begumpet", "BL13", "Blue Line", "#1976D2", 9, False, None, 17.4375, 78.4597),
    ("Ameerpet (Blue)", "BL14", "Blue Line", "#1976D2", 10, True, "Red Line,Blue Line", 17.4375, 78.4483),
    ("Madhura Nagar", "BL15", "Blue Line", "#1976D2", 11, False, None, 17.4375, 78.4345),
    ("Yusufguda", "BL16", "Blue Line", "#1976D2", 12, False, None, 17.4352, 78.4264),
    ("Jubilee Hills Check Post", "BL18", "Blue Line", "#1976D2", 13, False, None, 17.4288, 78.4126),
    ("Madhapur", "BL20", "Blue Line", "#1976D2", 14, False, None, 17.4372, 78.3982),
    ("Durgam Cheruvu", "BL21", "Blue Line", "#1976D2", 15, False, None, 17.4428, 78.3877),
    ("HITEC City", "BL22", "Blue Line", "#1976D2", 16, False, None, 17.4435, 78.3772),
    ("Raidurg", "BL23", "Blue Line", "#1976D2", 17, False, None, 17.4422, 78.3716),

    # Green Line (JBS Parade Ground -> MG Bus Station)
    ("JBS Parade Ground", "GR01", "Green Line", "#388E3C", 1, True, "Blue Line,Green Line", 17.4426, 78.4978),
    ("Secunderabad West", "GR02", "Green Line", "#388E3C", 2, False, None, 17.4337, 78.4991),
    ("Gandhi Hospital", "GR03", "Green Line", "#388E3C", 3, False, None, 17.4255, 78.5019),
    ("Musheerabad", "GR04", "Green Line", "#388E3C", 4, False, None, 17.4163, 78.4997),
    ("RTC X Roads", "GR05", "Green Line", "#388E3C", 5, False, None, 17.4067, 78.4968),
    ("Chikkadpally", "GR06", "Green Line", "#388E3C", 6, False, None, 17.4004, 78.4945),
    ("Narayanguda", "GR07", "Green Line", "#388E3C", 7, False, None, 17.3941, 78.4901),
    ("Sultan Bazar (Green)", "GR08", "Green Line", "#388E3C", 8, False, None, 17.3866, 78.4852),
    ("MG Bus Station (Green)", "GR09", "Green Line", "#388E3C", 9, True, "Red Line,Green Line", 17.3782, 78.4807),
]

BUS_STOPS_SEED = [
    ("Miyapur X Roads", "Miyapur", "Hyderabad", "Telangana", 17.4968, 78.3568),
    ("Kukatpally Bus Stop", "Kukatpally", "Hyderabad", "Telangana", 17.4849, 78.4138),
    ("SR Nagar Bus Stop", "SR Nagar", "Hyderabad", "Telangana", 17.4418, 78.4426),
    ("Ameerpet Bus Stop", "Ameerpet", "Hyderabad", "Telangana", 17.4375, 78.4483),
    ("Secunderabad Railway Station", "Secunderabad", "Hyderabad", "Telangana", 17.4344, 78.5013),
    ("Paradise Circle", "Paradise", "Hyderabad", "Telangana", 17.4435, 78.4871),
    ("Begumpet Bus Stop", "Begumpet", "Hyderabad", "Telangana", 17.4375, 78.4597),
    ("Koti Bus Terminal", "Koti", "Hyderabad", "Telangana", 17.3850, 78.4867),
    ("MGBS Bus Terminal", "MG Bus Station (MGBS)", "Hyderabad", "Telangana", 17.3782, 78.4807),
    ("Mehdipatnam Bus Terminal", "Mehdipatnam", "Hyderabad", "Telangana", 17.3958, 78.4312),
    ("Gachibowli Circle", "Gachibowli", "Hyderabad", "Telangana", 17.4401, 78.3489),
    ("HITEC City Cyber Towers", "HITEC City", "Hyderabad", "Telangana", 17.4435, 78.3772),
    ("Kondapur Bus Stop", "Kondapur", "Hyderabad", "Telangana", 17.4622, 78.3568),
    ("Madhapur Bus Stop", "Madhapur", "Hyderabad", "Telangana", 17.4372, 78.3982),
    ("LB Nagar Ring Road", "LB Nagar", "Hyderabad", "Telangana", 17.3457, 78.5522),
    ("Dilsukhnagar Bus Depot", "Dilsukhnagar", "Hyderabad", "Telangana", 17.3688, 78.5247),
    ("Uppal Bus Depot", "Uppal", "Hyderabad", "Telangana", 17.4009, 78.5600),
    ("Charminar Bus Stand", "Charminar", "Hyderabad", "Telangana", 17.3616, 78.4747),
    ("Banjara Hills Road No 1", "Banjara Hills", "Hyderabad", "Telangana", 17.4156, 78.4347),
    ("Patancheru Bus Stand", "Patancheru", "Hyderabad", "Telangana", 17.5287, 78.2643),
    ("Warangal Bus Station", "Warangal", "Warangal", "Telangana", 17.9689, 79.5941),
    ("Vijayawada PNBS", "Vijayawada", "Vijayawada", "Andhra Pradesh", 16.5062, 80.6480),
    ("Guntur NTR Bus Station", "Guntur", "Guntur", "Andhra Pradesh", 16.3067, 80.4365),
    ("Visakhapatnam RTC Complex", "Visakhapatnam", "Visakhapatnam", "Andhra Pradesh", 17.6868, 83.2185),
    ("Tirupati CBS", "Tirupati", "Tirupati", "Andhra Pradesh", 13.6288, 79.4192),
]

TRANSPORT_ROUTES_SEED = [
    # Curated TSRTC City Bus Corridors (bidirectional support handled by search service)
    (
        "10K",
        "TSRTC 10K: Secunderabad - Kukatpally - KPHB",
        "bus",
        "Secunderabad",
        "KPHB Colony",
        [
            {"name": "Secunderabad", "lat": 17.4344, "lng": 78.5013},
            {"name": "Paradise", "lat": 17.4435, "lng": 78.4871},
            {"name": "Begumpet", "lat": 17.4375, "lng": 78.4597},
            {"name": "Ameerpet", "lat": 17.4375, "lng": 78.4483},
            {"name": "SR Nagar", "lat": 17.4418, "lng": 78.4426},
            {"name": "Erragadda", "lat": 17.4526, "lng": 78.4368},
            {"name": "Balanagar", "lat": 17.4694, "lng": 78.4316},
            {"name": "Kukatpally", "lat": 17.4849, "lng": 78.4138},
            {"name": "KPHB Colony", "lat": 17.4938, "lng": 78.4017},
        ],
        16.5,
        52,
        30.0,
        "Curated TSRTC Metro Express estimate (every ~15-20 min)",
    ),
    (
        "218D",
        "TSRTC 218D: Miyapur - Ameerpet - Koti - LB Nagar",
        "bus",
        "Miyapur",
        "LB Nagar",
        [
            {"name": "Miyapur", "lat": 17.4968, "lng": 78.3568},
            {"name": "KPHB Colony", "lat": 17.4938, "lng": 78.4017},
            {"name": "Kukatpally", "lat": 17.4849, "lng": 78.4138},
            {"name": "SR Nagar", "lat": 17.4418, "lng": 78.4426},
            {"name": "Ameerpet", "lat": 17.4375, "lng": 78.4483},
            {"name": "Panjagutta", "lat": 17.4257, "lng": 78.4508},
            {"name": "Khairatabad", "lat": 17.4106, "lng": 78.4608},
            {"name": "Lakdikapul", "lat": 17.4036, "lng": 78.4633},
            {"name": "Nampally", "lat": 17.3921, "lng": 78.4682},
            {"name": "Koti", "lat": 17.3850, "lng": 78.4867},
            {"name": "MG Bus Station (MGBS)", "lat": 17.3782, "lng": 78.4807},
            {"name": "Dilsukhnagar", "lat": 17.3688, "lng": 78.5247},
            {"name": "LB Nagar", "lat": 17.3457, "lng": 78.5522},
        ],
        30.5,
        88,
        40.0,
        "Curated TSRTC City Ordinary/Express estimate",
    ),
    (
        "127K",
        "TSRTC 127K: Koti - Banjara Hills - HITEC City - Kondapur",
        "bus",
        "Koti",
        "Kondapur",
        [
            {"name": "Koti", "lat": 17.3850, "lng": 78.4867},
            {"name": "Lakdikapul", "lat": 17.4036, "lng": 78.4633},
            {"name": "Panjagutta", "lat": 17.4257, "lng": 78.4508},
            {"name": "Banjara Hills", "lat": 17.4156, "lng": 78.4347},
            {"name": "Jubilee Hills Check Post", "lat": 17.4288, "lng": 78.4126},
            {"name": "Madhapur", "lat": 17.4372, "lng": 78.3982},
            {"name": "HITEC City", "lat": 17.4435, "lng": 78.3772},
            {"name": "Kondapur", "lat": 17.4622, "lng": 78.3568},
        ],
        21.0,
        65,
        35.0,
        "Curated TSRTC IT Corridor bus estimate",
    ),
    (
        "216",
        "TSRTC 216: Mehdipatnam - Gachibowli - HITEC City",
        "bus",
        "Mehdipatnam",
        "HITEC City",
        [
            {"name": "Mehdipatnam", "lat": 17.3958, "lng": 78.4312},
            {"name": "Gachibowli", "lat": 17.4401, "lng": 78.3489},
            {"name": "Raidurg", "lat": 17.4422, "lng": 78.3716},
            {"name": "HITEC City", "lat": 17.4435, "lng": 78.3772},
            {"name": "Madhapur", "lat": 17.4372, "lng": 78.3982},
        ],
        15.8,
        46,
        30.0,
        "Curated TSRTC Gachibowli corridor estimate",
    ),
    (
        "10H",
        "TSRTC 10H: Secunderabad - Begumpet - Ameerpet - HITEC City - Kondapur",
        "bus",
        "Secunderabad",
        "Kondapur",
        [
            {"name": "Secunderabad", "lat": 17.4344, "lng": 78.5013},
            {"name": "Paradise", "lat": 17.4435, "lng": 78.4871},
            {"name": "Begumpet", "lat": 17.4375, "lng": 78.4597},
            {"name": "Ameerpet", "lat": 17.4375, "lng": 78.4483},
            {"name": "Madhura Nagar", "lat": 17.4375, "lng": 78.4345},
            {"name": "Jubilee Hills Check Post", "lat": 17.4288, "lng": 78.4126},
            {"name": "Madhapur", "lat": 17.4372, "lng": 78.3982},
            {"name": "HITEC City", "lat": 17.4435, "lng": 78.3772},
            {"name": "Kondapur", "lat": 17.4622, "lng": 78.3568},
        ],
        22.0,
        68,
        35.0,
        "Curated TSRTC Metro Express estimate",
    ),
    (
        "222A",
        "TSRTC 222A: Koti - Ameerpet - Kukatpally - Miyapur - Patancheru",
        "bus",
        "Koti",
        "Patancheru",
        [
            {"name": "Koti", "lat": 17.3850, "lng": 78.4867},
            {"name": "Nampally", "lat": 17.3921, "lng": 78.4682},
            {"name": "Khairatabad", "lat": 17.4106, "lng": 78.4608},
            {"name": "Ameerpet", "lat": 17.4375, "lng": 78.4483},
            {"name": "SR Nagar", "lat": 17.4418, "lng": 78.4426},
            {"name": "Kukatpally", "lat": 17.4849, "lng": 78.4138},
            {"name": "Miyapur", "lat": 17.4968, "lng": 78.3568},
            {"name": "Patancheru", "lat": 17.5287, "lng": 78.2643},
        ],
        34.0,
        95,
        45.0,
        "Curated TSRTC NH-65 corridor estimate",
    ),
    (
        "290U",
        "TSRTC 290U: Secunderabad - Tarnaka - Uppal - Nagole - LB Nagar",
        "bus",
        "Secunderabad",
        "LB Nagar",
        [
            {"name": "Secunderabad", "lat": 17.4344, "lng": 78.5013},
            {"name": "Tarnaka", "lat": 17.4279, "lng": 78.5313},
            {"name": "Habsiguda", "lat": 17.4201, "lng": 78.5403},
            {"name": "Uppal", "lat": 17.4009, "lng": 78.5600},
            {"name": "Nagole", "lat": 17.3908, "lng": 78.5594},
            {"name": "LB Nagar", "lat": 17.3457, "lng": 78.5522},
        ],
        18.2,
        55,
        30.0,
        "Curated TSRTC East Hyderabad Ring corridor estimate",
    ),
    (
        "49M",
        "TSRTC 49M: Secunderabad - Khairatabad - Mehdipatnam - Charminar",
        "bus",
        "Secunderabad",
        "Charminar",
        [
            {"name": "Secunderabad", "lat": 17.4344, "lng": 78.5013},
            {"name": "Paradise", "lat": 17.4435, "lng": 78.4871},
            {"name": "Khairatabad", "lat": 17.4106, "lng": 78.4608},
            {"name": "Mehdipatnam", "lat": 17.3958, "lng": 78.4312},
            {"name": "MG Bus Station (MGBS)", "lat": 17.3782, "lng": 78.4807},
            {"name": "Charminar", "lat": 17.3616, "lng": 78.4747},
        ],
        16.0,
        50,
        25.0,
        "Curated TSRTC Central-South link estimate",
    ),
    (
        "219",
        "TSRTC 219: Kukatpally - Kondapur - Gachibowli",
        "bus",
        "Kukatpally",
        "Gachibowli",
        [
            {"name": "Kukatpally", "lat": 17.4849, "lng": 78.4138},
            {"name": "KPHB Colony", "lat": 17.4938, "lng": 78.4017},
            {"name": "Kondapur", "lat": 17.4622, "lng": 78.3568},
            {"name": "HITEC City", "lat": 17.4435, "lng": 78.3772},
            {"name": "Gachibowli", "lat": 17.4401, "lng": 78.3489},
        ],
        13.5,
        42,
        25.0,
        "Curated TSRTC Kukatpally-IT Hub link estimate",
    ),
    # Curated Intercity TSRTC / APSRTC Bus Corridors
    (
        "TG-WGL",
        "TSRTC Super Luxury: Hyderabad (MGBS) - Uppal - Warangal - Hanamkonda",
        "bus",
        "MG Bus Station (MGBS)",
        "Hanamkonda",
        [
            {"name": "MG Bus Station (MGBS)", "lat": 17.3782, "lng": 78.4807},
            {"name": "Uppal", "lat": 17.4009, "lng": 78.5600},
            {"name": "Warangal", "lat": 17.9689, "lng": 79.5941},
            {"name": "Hanamkonda", "lat": 18.0072, "lng": 79.5584},
        ],
        148.0,
        210,
        260.0,
        "Curated TSRTC intercity corridor estimate",
    ),
    (
        "TSAP-VJA",
        "TSRTC / APSRTC Express: Hyderabad (MGBS) - LB Nagar - Nalgonda - Vijayawada - Guntur",
        "bus",
        "MG Bus Station (MGBS)",
        "Guntur",
        [
            {"name": "MG Bus Station (MGBS)", "lat": 17.3782, "lng": 78.4807},
            {"name": "LB Nagar", "lat": 17.3457, "lng": 78.5522},
            {"name": "Nalgonda", "lat": 17.0575, "lng": 79.2684},
            {"name": "Vijayawada", "lat": 16.5062, "lng": 80.6480},
            {"name": "Guntur", "lat": 16.3067, "lng": 80.4365},
        ],
        295.0,
        360,
        480.0,
        "Curated Telangana-AP intercity express estimate",
    ),
    (
        "AP-COAST",
        "APSRTC Coastal Express: Vijayawada - Rajahmundry - Kakinada - Visakhapatnam",
        "bus",
        "Vijayawada",
        "Visakhapatnam",
        [
            {"name": "Vijayawada", "lat": 16.5062, "lng": 80.6480},
            {"name": "Rajahmundry", "lat": 17.0005, "lng": 81.8040},
            {"name": "Kakinada", "lat": 16.9891, "lng": 82.2475},
            {"name": "Visakhapatnam", "lat": 17.6868, "lng": 83.2185},
        ],
        355.0,
        420,
        550.0,
        "Curated APSRTC coastal corridor estimate",
    ),
]

BIKE_MODELS_SEED = [
    ("Hero", "Hero Splendor Plus", 97, 60.0, "Illustrative approximate estimate (update with your actual mileage)"),
    ("Honda", "Honda Shine", 124, 55.0, "Illustrative approximate estimate (update with your actual mileage)"),
    ("Honda", "Honda SP 125", 124, 60.0, "Illustrative approximate estimate (update with your actual mileage)"),
    ("Bajaj", "Bajaj Pulsar 125", 124, 50.0, "Illustrative approximate estimate (update with your actual mileage)"),
    ("Bajaj", "Bajaj Pulsar 150", 149, 45.0, "Illustrative approximate estimate (update with your actual mileage)"),
    ("TVS", "TVS Raider 125", 125, 56.0, "Illustrative approximate estimate (update with your actual mileage)"),
    ("TVS", "TVS Apache RTR 160", 160, 45.0, "Illustrative approximate estimate (update with your actual mileage)"),
    ("Yamaha", "Yamaha FZ", 149, 45.0, "Illustrative approximate estimate (update with your actual mileage)"),
    ("Royal Enfield", "Royal Enfield Classic 350", 349, 35.0, "Illustrative approximate estimate (update with your actual mileage)"),
]

PETROL_PRICES_SEED = [
    ("Hyderabad", "Telangana", 107.41, "reference_estimate", "Illustrative Telangana reference price — update manually with current pump rate"),
    ("Warangal", "Telangana", 107.20, "reference_estimate", "Illustrative Telangana reference price — update manually with current pump rate"),
    ("Karimnagar", "Telangana", 107.60, "reference_estimate", "Illustrative Telangana reference price — update manually with current pump rate"),
    ("Nizamabad", "Telangana", 108.10, "reference_estimate", "Illustrative Telangana reference price — update manually with current pump rate"),
    ("Khammam", "Telangana", 107.80, "reference_estimate", "Illustrative Telangana reference price — update manually with current pump rate"),
    ("Vijayawada", "Andhra Pradesh", 109.10, "reference_estimate", "Illustrative Andhra Pradesh reference price — update manually with current pump rate"),
    ("Visakhapatnam", "Andhra Pradesh", 108.45, "reference_estimate", "Illustrative Andhra Pradesh reference price — update manually with current pump rate"),
    ("Tirupati", "Andhra Pradesh", 109.50, "reference_estimate", "Illustrative Andhra Pradesh reference price — update manually with current pump rate"),
    ("Guntur", "Andhra Pradesh", 109.25, "reference_estimate", "Illustrative Andhra Pradesh reference price — update manually with current pump rate"),
]


def seed_database(db: Session) -> None:
    """Idempotently populate reference locations, metro, bus, bikes, and petrol prices."""
    if db.query(Location).count() == 0:
        location_map = {}
        for name, city, state, area_type, lat, lng, is_metro, is_bus in LOCATIONS_SEED:
            loc = Location(
                name=name,
                city=city,
                state=state,
                area_type=area_type,
                latitude=lat,
                longitude=lng,
                is_metro_available=is_metro,
                is_bus_available=is_bus,
            )
            db.add(loc)
            db.flush()
            location_map[name] = loc.id

        for name, code, line_name, line_color, seq, is_inter, inter_lines, lat, lng in METRO_STATIONS_SEED:
            base_name = name.replace(" (Blue)", "").replace(" (Green)", "")
            if base_name == "JBS Parade Ground":
                base_name = "Parade Ground"
            elif base_name == "Secunderabad East" or base_name == "Secunderabad West":
                base_name = "Secunderabad"
            elif base_name == "Sultan Bazar":
                base_name = "Koti"
            db.add(
                MetroStation(
                    name=name,
                    code=code,
                    line_name=line_name,
                    line_color=line_color,
                    sequence_order=seq,
                    is_interchange=is_inter,
                    interchange_lines=inter_lines,
                    latitude=lat,
                    longitude=lng,
                    location_id=location_map.get(base_name),
                )
            )

        for name, area, city, state, lat, lng in BUS_STOPS_SEED:
            db.add(
                BusStop(
                    name=name,
                    area=area,
                    city=city,
                    state=state,
                    latitude=lat,
                    longitude=lng,
                    location_id=location_map.get(area),
                )
            )

    if db.query(TransportRoute).count() == 0:
        for code, rname, ttype, origin, dest, stops, dist, dur, fare, note in TRANSPORT_ROUTES_SEED:
            db.add(
                TransportRoute(
                    route_code=code,
                    route_name=rname,
                    transport_type=ttype,
                    origin_name=origin,
                    destination_name=dest,
                    stops_json=json.dumps(stops),
                    distance_km=dist,
                    estimated_duration_min=dur,
                    estimated_fare_inr=fare,
                    frequency_note=note,
                    is_curated_estimate=True,
                )
            )

    if db.query(BikeModel).count() == 0:
        for brand, model_name, cc, mileage, note in BIKE_MODELS_SEED:
            db.add(
                BikeModel(
                    brand=brand,
                    model_name=model_name,
                    engine_cc=cc,
                    approx_mileage_kmpl=mileage,
                    mileage_note=note,
                    is_custom=False,
                )
            )

    if db.query(PetrolPrice).count() == 0:
        for loc_name, state, price, src_type, note in PETROL_PRICES_SEED:
            db.add(
                PetrolPrice(
                    location_name=loc_name,
                    state=state,
                    price_per_litre=price,
                    price_date=date.today(),
                    source_type=src_type,
                    source_note=note,
                )
            )

    db.commit()
