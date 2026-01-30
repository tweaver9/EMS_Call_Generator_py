"""Call record generator."""

import random
from datetime import datetime, timedelta, timezone
from typing import Dict, Any
from .time_utils import to_iso, get_call_number


# Cities with subdivisions - these have Upper/Lower/City Limits/etc.
# Format: city_name -> list of subdivision suffixes
CITIES_WITH_SUBDIVISIONS = {
    "New Orleans": ["East", "West", "Uptown", "Downtown", "Algiers", "Lakeview", "Bywater", "Marigny", "Gentilly"],
    "Baton Rouge": ["North", "South", "Central", "East", "West", "Mid-City"],
    "Shreveport": ["North", "South", "East", "West", "City Limits", "Downtown"],
    "Lafayette": ["City Limits", "North", "South", "East", "West", "Central"],
    "Lake Charles": ["City Limits", "North", "South", "East", "West"],
    "Monroe": ["City Limits", "North", "South", "East", "West"],
    "Alexandria": ["City Limits", "North", "South", "East", "West"],
    "Houma": ["City Limits", "East", "West", "North", "South"],
    "Slidell": ["City Limits", "North", "South", "East", "West"],
    "Bogalusa": ["Upper", "Lower", "City Limits", "North", "South"],
    "Hammond": ["City Limits", "North", "South", "East", "West"],
    "Ruston": ["City Limits", "North", "South", "East"],
    "Natchitoches": ["City Limits", "North", "South", "Parish"],
    "Thibodaux": ["City Limits", "North", "South", "East", "West"],
    "Opelousas": ["City Limits", "North", "South", "East", "West"],
    "Sulphur": ["City Limits", "North", "South", "East"],
    "Crowley": ["City Limits", "North", "South", "East", "West"],
    "Abbeville": ["City Limits", "North", "South"],
    "Morgan City": ["City Limits", "East", "West"],
    "Minden": ["City Limits", "North", "South"],
    "Jennings": ["City Limits", "North", "South"],
    "Eunice": ["City Limits", "North", "South"],
    "Bastrop": ["City Limits", "North", "South"],
    "DeRidder": ["City Limits", "North", "South", "East", "West"],
}

# Cities/towns/villages mapped to their parishes
# These use the parish as the response area
CITY_TO_PARISH = {
    "Kenner": "Jefferson Parish",
    "Bossier City": "Bossier Parish",
    "Metairie": "Jefferson Parish",
    "Marrero": "Jefferson Parish",
    "Laplace": "St. John the Baptist Parish",
    "Prairieville": "Ascension Parish",
    "Terrytown": "Jefferson Parish",
    "Zachary": "East Baton Rouge Parish",
    "Gretna": "Jefferson Parish",
    "Chalmette": "St. Bernard Parish",
    "Mandeville": "St. Tammany Parish",
    "Covington": "St. Tammany Parish",
    "Pineville": "Rapides Parish",
    "Baker": "East Baton Rouge Parish",
    "West Monroe": "Ouachita Parish",
    "Denham Springs": "Livingston Parish",
    "Gonzales": "Ascension Parish",
    "Rayne": "Acadia Parish",
    "Westwego": "Jefferson Parish",
    "Donaldsonville": "Ascension Parish",
    "Kaplan": "Vermilion Parish",
    "Ville Platte": "Evangeline Parish",
    "Breaux Bridge": "St. Martin Parish",
    "Franklin": "St. Mary Parish",
    "Winnfield": "Winn Parish",
    "Bunkie": "Avoyelles Parish",
    "Plaquemine": "Iberville Parish",
    "Ponchatoula": "Tangipahoa Parish",
    "Amite": "Tangipahoa Parish",
    "Independence": "Tangipahoa Parish",
    "Franklinton": "Washington Parish",
    "Bogalusa": "Washington Parish",
    "Abita Springs": "St. Tammany Parish",
    "Pearl River": "St. Tammany Parish",
    "Lacombe": "St. Tammany Parish",
    "Madisonville": "St. Tammany Parish",
    "Folsom": "St. Tammany Parish",
    "Robert": "Tangipahoa Parish",
    "Springfield": "Livingston Parish",
    "Walker": "Livingston Parish",
    "Albany": "Livingston Parish",
    "Livingston": "Livingston Parish",
    "Watson": "Livingston Parish",
    "Greensburg": "St. Helena Parish",
    "Clinton": "East Feliciana Parish",
    "Jackson": "East Feliciana Parish",
    "Slaughter": "East Feliciana Parish",
    "Wilson": "East Feliciana Parish",
    "Norwood": "East Feliciana Parish",
    "St. Francisville": "West Feliciana Parish",
    "New Roads": "Pointe Coupee Parish",
    "Livonia": "Pointe Coupee Parish",
    "Morganza": "Pointe Coupee Parish",
    "Port Allen": "West Baton Rouge Parish",
    "Addis": "West Baton Rouge Parish",
    "Brusly": "West Baton Rouge Parish",
    "Erwinville": "West Baton Rouge Parish",
    "Maringouin": "Iberville Parish",
    "Rosedale": "Iberville Parish",
    "White Castle": "Iberville Parish",
    "Napoleonville": "Assumption Parish",
    "Belle Rose": "Assumption Parish",
    "Paincourtville": "Assumption Parish",
    "Pierre Part": "Assumption Parish",
    "Donner": "Terrebonne Parish",
    "Schriever": "Terrebonne Parish",
    "Gray": "Terrebonne Parish",
    "Dulac": "Terrebonne Parish",
    "Montegut": "Terrebonne Parish",
    "Chauvin": "Terrebonne Parish",
    "Lockport": "Lafourche Parish",
    "Larose": "Lafourche Parish",
    "Cut Off": "Lafourche Parish",
    "Galliano": "Lafourche Parish",
    "Golden Meadow": "Lafourche Parish",
    "Raceland": "Lafourche Parish",
    "Mathews": "Lafourche Parish",
    "Berwick": "St. Mary Parish",
    "Patterson": "St. Mary Parish",
    "Baldwin": "St. Mary Parish",
    "Centerville": "St. Mary Parish",
    "Jeanerette": "Iberia Parish",
    "New Iberia": "Iberia Parish",
    "Delcambre": "Iberia Parish",
    "Loreauville": "Iberia Parish",
    "Erath": "Vermilion Parish",
    "Gueydan": "Vermilion Parish",
    "Maurice": "Vermilion Parish",
    "Youngsville": "Lafayette Parish",
    "Broussard": "Lafayette Parish",
    "Carencro": "Lafayette Parish",
    "Scott": "Lafayette Parish",
    "Duson": "Lafayette Parish",
    "Sunset": "St. Landry Parish",
    "Grand Coteau": "St. Landry Parish",
    "Arnaudville": "St. Landry Parish",
    "Leonville": "St. Landry Parish",
    "Port Barre": "St. Landry Parish",
    "Melville": "St. Landry Parish",
    "Palmetto": "St. Landry Parish",
    "Washington": "St. Landry Parish",
    "Church Point": "Acadia Parish",
    "Iota": "Acadia Parish",
    "Mermentau": "Acadia Parish",
    "Estherwood": "Acadia Parish",
    "Morse": "Acadia Parish",
    "Mamou": "Evangeline Parish",
    "Basile": "Evangeline Parish",
    "Pine Prairie": "Evangeline Parish",
    "Turkey Creek": "Evangeline Parish",
    "Oakdale": "Allen Parish",
    "Oberlin": "Allen Parish",
    "Kinder": "Allen Parish",
    "Elizabeth": "Allen Parish",
    "Reeves": "Allen Parish",
    "Rosepine": "Vernon Parish",
    "Leesville": "Vernon Parish",
    "Fort Polk": "Vernon Parish",
    "Anacoco": "Vernon Parish",
    "Hornbeck": "Vernon Parish",
    "Pitkin": "Vernon Parish",
    "Simpson": "Vernon Parish",
    "Merryville": "Beauregard Parish",
    "Longville": "Beauregard Parish",
    "Ragley": "Beauregard Parish",
    "Sugartown": "Beauregard Parish",
    "Singer": "Beauregard Parish",
    "Vinton": "Calcasieu Parish",
    "Westlake": "Calcasieu Parish",
    "Iowa": "Calcasieu Parish",
    "Bell City": "Calcasieu Parish",
    "Hackberry": "Cameron Parish",
    "Cameron": "Cameron Parish",
    "Creole": "Cameron Parish",
    "Grand Chenier": "Cameron Parish",
    "Welsh": "Jefferson Davis Parish",
    "Elton": "Jefferson Davis Parish",
    "Fenton": "Jefferson Davis Parish",
    "Lake Arthur": "Jefferson Davis Parish",
    "Lacassine": "Jefferson Davis Parish",
    "Roanoke": "Jefferson Davis Parish",
}

# All cities for address generation
ALL_CITIES = list(CITIES_WITH_SUBDIVISIONS.keys()) + list(CITY_TO_PARISH.keys())


CHIEF_COMPLAINTS = [
    "Chest Pain", "Difficulty Breathing", "Abdominal Pain", "Altered Mental Status",
    "Seizure", "Stroke Symptoms", "Trauma - Fall", "Trauma - MVA", "Trauma - Assault",
    "Cardiac Arrest", "Unconscious", "Diabetic Emergency", "Allergic Reaction",
    "Overdose", "Bleeding", "Burns", "Fracture", "Pregnancy/Childbirth",
    "Psychiatric Emergency", "Syncope", "Weakness", "Fever", "Headache",
    "Back Pain", "Nausea/Vomiting", "Respiratory Distress", "Choking",
    "Drowning", "Electrocution", "Hypothermia", "Hyperthermia", "Dehydration",
    "Trauma - Gunshot", "Trauma - Stabbing", "Trauma - Crush Injury", "Trauma - Amputation",
    "Trauma - Burns", "Trauma - Animal Bite", "Trauma - Industrial Accident",
    "Cardiac - Arrhythmia", "Cardiac - Palpitations", "Cardiac - Hypertension",
    "Respiratory - Asthma", "Respiratory - COPD", "Respiratory - Pneumonia",
    "Neurological - Confusion", "Neurological - Dizziness", "Neurological - Numbness",
    "GI - Vomiting", "GI - Diarrhea", "GI - Constipation", "GI - GI Bleed",
    "OB/GYN - Labor", "OB/GYN - Miscarriage", "OB/GYN - Vaginal Bleeding",
    "Pediatric - Fever", "Pediatric - Seizure", "Pediatric - Respiratory Distress",
    "Geriatric - Fall", "Geriatric - Weakness", "Geriatric - Altered Mental Status",
    "Behavioral - Suicidal", "Behavioral - Violent", "Behavioral - Psychosis",
    "Toxicological - Poisoning", "Toxicological - Drug Overdose", "Toxicological - Alcohol Intoxication",
    "Environmental - Heat Stroke", "Environmental - Frostbite", "Environmental - Lightning Strike",
    "Allergic - Anaphylaxis", "Allergic - Rash", "Allergic - Hives",
    "Musculoskeletal - Sprain", "Musculoskeletal - Strain", "Musculoskeletal - Dislocation",
    "Eye - Foreign Body", "Eye - Chemical Burn", "Eye - Trauma",
    "ENT - Nosebleed", "ENT - Ear Pain", "ENT - Sore Throat",
    "Dental - Toothache", "Dental - Broken Tooth", "Dental - Abscess",
    "General - Malaise", "General - Fatigue", "General - Pain",
]


STREET_NAMES = [
    "Main St", "Oak Ave", "Maple Dr", "Pine Rd", "Cedar Ln",
    "Elm St", "Washington Ave", "Jefferson Blvd", "Lincoln Dr", "Madison St",
    "Park Ave", "Lake Dr", "River Rd", "Church St", "School Rd",
    "Mill St", "Bridge Ave", "Hill Dr", "Valley Rd", "Forest Ln",
    "Sunset Blvd", "Sunrise Ave", "Meadow Dr", "Garden St", "Spring Rd",
    "First St", "Second St", "Third St", "Fourth St", "Fifth St",
    "Sixth St", "Seventh St", "Eighth St", "Ninth St", "Tenth St",
    "Bayou Rd", "Canal St", "Levee Rd", "Plantation Dr", "Magnolia Ave",
    "Azalea Ln", "Camellia Dr", "Dogwood St", "Pecan Ave", "Willow Way",
    "Cypress Ct", "Live Oak Blvd", "Peachtree Ln", "Hickory Dr", "Birch St",
    "Poplar Ave", "Sycamore Rd", "Walnut St", "Chestnut Dr", "Beech Ln",
    "Highway 90", "Highway 61", "Highway 190", "Highway 165", "Highway 171",
    "Old Spanish Trail", "Airline Hwy", "Veterans Blvd", "Causeway Blvd", "Esplanade Ave",
    "St. Charles Ave", "Magazine St", "Tchoupitoulas St", "Carrollton Ave", "Napoleon Ave",
    "Louisiana Ave", "Jackson Ave", "Claiborne Ave", "Rampart St", "Bourbon St",
    "Royal St", "Chartres St", "Decatur St", "Canal Blvd", "City Park Ave",
    "Gentilly Blvd", "Elysian Fields Ave", "St. Claude Ave", "Press St", "Poland Ave",
    "Florida Ave", "Louisa St", "Desire St", "Abundance St", "Piety St",
    "North St", "South St", "East St", "West St", "Center St",
    "College Ave", "University Dr", "Campus Rd", "Stadium Dr", "Athletic Way",
    "Industrial Blvd", "Commerce St", "Business Park Dr", "Corporate Dr", "Enterprise Way",
    "Frontage Rd", "Service Rd", "Access Rd", "Connector Rd", "Bypass Rd",
    "Country Club Dr", "Golf Course Rd", "Fairway Ln", "Green St", "Clubhouse Dr",
    "Lakeshore Dr", "Lakefront Ave", "Waterfront St", "Harbor Dr", "Marina Way",
    "Riverfront St", "Riverside Dr", "Bayfront Ave", "Beachside Dr", "Coastal Hwy",
    "Parish Rd", "County Line Rd", "State Route", "Farm Rd", "Ranch Rd",
    "Plantation Rd", "Estate Dr", "Manor Ln", "Villa Way", "Chateau Ct",
    "Ridge Rd", "Summit Dr", "Mountain View", "Valley View", "Hillside Dr",
    "Meadowbrook Ln", "Brookside Dr", "Creekside Way", "Streamside Ct", "Pondside Rd",
    "Woodland Dr", "Forest Hills", "Timberline Rd", "Pinecrest Dr", "Oakwood Ave",
    "Parkwood Blvd", "Greenwood St", "Rosewood Dr", "Lakewood Ave", "Ridgewood Ln",
]


class CallGenerator:
    """Generates realistic 911 call records."""
    
    def __init__(self, seed: int = None):
        """Initialize generator with optional seed."""
        self.rng = random.Random(seed)
        self.call_sequence = 0
        self.current_date = None
    
    def reset_sequence_for_date(self, dt: datetime):
        """Reset call sequence when date changes."""
        date_key = dt.date()
        if self.current_date != date_key:
            self.current_date = date_key
            self.call_sequence = 0
    
    def generate_call(self, call_time: datetime) -> Dict[str, Any]:
        """Generate a single call record.
        
        Args:
            call_time: The time when the call came in (call_in_queue_at)
        
        Returns:
            Dictionary with all call fields
        """
        # Ensure timezone
        if call_time.tzinfo is None:
            call_time = call_time.replace(tzinfo=timezone.utc)
        
        # Reset sequence if date changed
        self.reset_sequence_for_date(call_time)
        self.call_sequence += 1
        
        # Generate call number
        call_number = get_call_number(call_time, self.call_sequence)

        # Generate response area and city for address
        # Randomly choose between subdivision cities and parish cities
        if self.rng.random() < 0.5 and CITIES_WITH_SUBDIVISIONS:
            # Use a city with subdivisions
            city = self.rng.choice(list(CITIES_WITH_SUBDIVISIONS.keys()))
            subdivision = self.rng.choice(CITIES_WITH_SUBDIVISIONS[city])
            response_area = f"{city} {subdivision}"
            address_city = city
        else:
            # Use a parish-based city
            city = self.rng.choice(list(CITY_TO_PARISH.keys()))
            response_area = CITY_TO_PARISH[city]
            address_city = city

        unit = f"{self.rng.randint(1000, 9999)}"

        # Generate address
        street_num = self.rng.randint(100, 9999)
        street_name = self.rng.choice(STREET_NAMES)
        address = f"{street_num} {street_name}"

        chief_complaint = self.rng.choice(CHIEF_COMPLAINTS)
        
        # Generate timeline (all times must be increasing)
        call_in_queue_at = call_time
        
        # Unit enroute: 30 sec to 3 min after call
        enroute_delay = timedelta(seconds=self.rng.uniform(30, 180))
        unit_enroute_at = call_in_queue_at + enroute_delay
        
        # On scene: 3 to 12 min after enroute
        on_scene_delay = timedelta(seconds=self.rng.uniform(180, 720))
        on_scene_at = unit_enroute_at + on_scene_delay
        
        # Depart scene: 10 to 30 min after arrival
        depart_delay = timedelta(seconds=self.rng.uniform(600, 1800))
        depart_scene_at = on_scene_at + depart_delay
        
        # Arrived hospital: 5 to 20 min after departure
        hospital_delay = timedelta(seconds=self.rng.uniform(300, 1200))
        arrived_hospital_at = depart_scene_at + hospital_delay
        
        # Cleared: 5 to 15 min after hospital
        cleared_delay = timedelta(seconds=self.rng.uniform(300, 900))
        cleared_at = arrived_hospital_at + cleared_delay
        
        # Calculate response time
        response_time_sec = int((on_scene_at - call_in_queue_at).total_seconds())
        
        # Build record
        record = {
            "call_number": call_number,
            "response_area": response_area,
            "unit": unit,
            "address": address,
            "chief_complaint": chief_complaint,
            "call_in_queue_at": to_iso(call_in_queue_at),
            "unit_enroute_at": to_iso(unit_enroute_at),
            "on_scene_at": to_iso(on_scene_at),
            "depart_scene_at": to_iso(depart_scene_at),
            "arrived_hospital_at": to_iso(arrived_hospital_at),
            "cleared_at": to_iso(cleared_at),
            "response_time_sec": response_time_sec,
            "_call_time_dt": call_in_queue_at  # Internal field for rotation logic
        }

        return record

