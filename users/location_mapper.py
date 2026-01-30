# Soil type mapping based on Indian regions/locations
LOCATION_SOIL_MAP = {
    # Karnataka
    'bangalore': 'loamy',
    'bengaluru': 'loamy',
    'mysore': 'loamy',
    'mysuru': 'loamy',
    'mangalore': 'clay',
    'hubli': 'loamy',
    'belgaum': 'loamy',
    'davangere': 'loamy',
    
    # Maharashtra
    'mumbai': 'clay',
    'pune': 'loamy',
    'nagpur': 'clay',
    'nashik': 'loamy',
    'aurangabad': 'clay',
    
    # Tamil Nadu
    'chennai': 'clay',
    'coimbatore': 'loamy',
    'madurai': 'loamy',
    'salem': 'loamy',
    'trichy': 'loamy',
    'tiruchirappalli': 'loamy',
    
    # Andhra Pradesh & Telangana
    'hyderabad': 'clay',
    'vijayawada': 'clay',
    'visakhapatnam': 'sandy',
    'guntur': 'clay',
    'warangal': 'clay',
    
    # Kerala
    'kochi': 'clay',
    'thiruvananthapuram': 'clay',
    'kozhikode': 'clay',
    'thrissur': 'loamy',
    
    # Punjab & Haryana
    'chandigarh': 'loamy',
    'ludhiana': 'loamy',
    'amritsar': 'loamy',
    'jalandhar': 'loamy',
    'patiala': 'loamy',
    'ambala': 'loamy',
    'karnal': 'loamy',
    
    # Uttar Pradesh
    'lucknow': 'loamy',
    'kanpur': 'loamy',
    'agra': 'loamy',
    'varanasi': 'loamy',
    'meerut': 'loamy',
    
    # West Bengal
    'kolkata': 'clay',
    'howrah': 'clay',
    'durgapur': 'loamy',
    
    # Rajasthan
    'jaipur': 'sandy',
    'jodhpur': 'sandy',
    'udaipur': 'loamy',
    'kota': 'loamy',
    'bikaner': 'sandy',
    
    # Gujarat
    'ahmedabad': 'loamy',
    'surat': 'loamy',
    'vadodara': 'loamy',
    'rajkot': 'loamy',
    
    # Madhya Pradesh
    'bhopal': 'loamy',
    'indore': 'loamy',
    'gwalior': 'clay',
    'jabalpur': 'loamy',
    
    # Default for unknown locations
    'default': 'loamy'
}

def get_soil_type_from_location(location):
    """
    Determine soil type based on location
    """
    if not location:
        return 'loamy'
    
    location_lower = location.lower().strip()
    
    # Direct match
    if location_lower in LOCATION_SOIL_MAP:
        return LOCATION_SOIL_MAP[location_lower]
    
    # Partial match (if location contains city name)
    for city, soil in LOCATION_SOIL_MAP.items():
        if city in location_lower or location_lower in city:
            return soil
    
    # Default
    return LOCATION_SOIL_MAP['default']