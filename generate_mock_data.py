import random
import datetime
from collections import defaultdict

def escape(s):
    return s.replace("'", "''")

def generate_sql():
    random.seed(42)  # For reproducibility
    sql = ["USE medical_supply_ledger;", ""]
    
    # Configuration: 3+ years (Jan 2023 to March 2026)
    start_date = datetime.datetime(2023, 1, 1)
    end_date = datetime.datetime(2026, 3, 31)
    total_days = (end_date - start_date).days

    # 1. Pharmacies (5) - Indian locations
    pharmacies = [
        ("Apollo Health Pharmacy", "Shop 12, MG Road, Mumbai, Maharashtra"),
        ("Medplus Care", "45 Commercial Street, Bangalore, Karnataka"),
        ("Wellness Medico", "78 Park Street, Kolkata, West Bengal"),
        ("Care24 Pharmacy", "Plot 23, Jubilee Hills, Hyderabad, Telangana"),
        ("HealthFirst Chemist", "156 Connaught Place, New Delhi")
    ]
    sql.append("-- Insert Pharmacies")
    for p in pharmacies:
        sql.append(f"INSERT INTO PHARMACY (name, phone, email, address, password) VALUES ('{escape(p[0])}', '+91-{random.randint(70000,99999)}{random.randint(10000,99999)}', 'contact@{escape(p[0].replace(' ', '').lower())}.com', '{escape(p[1])}', 'password123');")
    sql.append("")

    # 2. Suppliers (10) - Indian suppliers
    indian_suppliers = [
        "Sun Pharma Distributors", "Cipla Healthcare Pvt Ltd", "Dr. Reddy's Suppliers",
        "Lupin Medical Supply", "Torrent Pharma Logistics", "Zydus Wellness Distribution",
        "Alkem Healthcare Supply", "Mankind Pharma Traders", "Glenmark Distributors",
        "Aurobindo Medical Solutions"
    ]
    suppliers = list(range(1, 11))
    sql.append("-- Insert Suppliers")
    for i, supplier_name in enumerate(indian_suppliers, 1):
        email = f"sales@{supplier_name.replace(' ', '').lower()}.co.in"
        address = f"Warehouse {i}, Industrial Area, Sector {i*10}, Gurgaon"
        sql.append(f"INSERT INTO SUPPLIER (supplier_name, phone, email, address) VALUES ('{escape(supplier_name)}', '+91-{random.randint(70000,99999)}{random.randint(10000,99999)}', '{email}', '{escape(address)}');")
    sql.append("")

    # 3. Medicines (50) - Indian medicine brands and generics
    categories = ['Antibiotic', 'Painkiller', 'Supplement', 'Antiviral', 'Antihistamine', 'Cardiovascular']
    indian_drug_names = ['Dolo', 'Crocin', 'Combiflam', 'Azithral', 'Augmentin', 
                          'Calpol', 'Disprin', 'Voveran', 'Sinarest', 'Cheston',
                          'Glycomet', 'Telma', 'Ecosprin', 'Pantop', 'Rantac']
    
    medicines = []
    sql.append("-- Insert Medicines")
    for i in range(1, 51):
        if i <= len(indian_drug_names):
            base_name = indian_drug_names[i-1]
            name = f"{base_name} {random.choice([250, 500, 650, 1000])}mg"
        else:
            generic_names = ['Paracetamol', 'Ibuprofen', 'Amoxicillin', 'Ciprofloxacin', 'Metformin']
            name = f"{random.choice(generic_names)} {random.choice([250, 500, 1000])}mg Type-{i}"
        
        cat = random.choice(categories)
        price = round(random.uniform(5.0, 150.0), 2)
        expiry = datetime.date(2028, 12, 31) # Far future expiry
        
        # Assign seasonality and trend
        seasonality = 'none'
        trend = 'stable'
        
        if cat in ['Antiviral', 'Antibiotic']:
            seasonality = random.choice(['winter', 'monsoon', 'none'])
        elif cat == 'Antihistamine':
            seasonality = random.choice(['spring', 'summer', 'none'])
        
        # 30% trending up, 20% trending down, 50% stable
        rand_val = random.random()
        if rand_val < 0.3:
            trend = 'up'
        elif rand_val < 0.5:
            trend = 'down'
        
        # Base demand - create some very popular medicines (stockout candidates)
        if i <= 10:  # First 10 are high-demand
            base_demand = random.randint(40, 80)
        elif i <= 25:  # Next 15 are moderate
            base_demand = random.randint(20, 40)
        else:  # Rest are lower demand
            base_demand = random.randint(5, 20)
        
        medicines.append({
            'id': i, 
            'price': price, 
            'name': name, 
            'category': cat,
            'seasonality': seasonality,
            'trend': trend,
            'base_demand': base_demand
        })
        sql.append(f"INSERT INTO MEDICINES (medicine_name, category, price, expiry_date) VALUES ('{escape(name)}', '{cat}', {price}, '{expiry}');")
    sql.append("")

    # 4. Customers (150) - Indian names
    customers = []
    indian_first_names_male = ['Rahul', 'Amit', 'Raj', 'Arjun', 'Vijay', 'Rohan', 'Aditya', 'Karan', 'Sahil', 'Varun',
                               'Akash', 'Nikhil', 'Sanjay', 'Manoj', 'Suresh', 'Ramesh', 'Ashok', 'Deepak', 'Anil', 'Ravi']
    indian_first_names_female = ['Priya', 'Anjali', 'Neha', 'Pooja', 'Sneha', 'Riya', 'Kavya', 'Divya', 'Shreya', 'Simran',
                                  'Meera', 'Nisha', 'Ananya', 'Isha', 'Sakshi', 'Aditi', 'Tanvi', 'Kritika', 'Pallavi', 'Swati']
    indian_last_names = ['Sharma', 'Verma', 'Patel', 'Kumar', 'Singh', 'Gupta', 'Reddy', 'Iyer', 'Mehta', 'Rao',
                         'Nair', 'Desai', 'Joshi', 'Kulkarni', 'Banerjee', 'Chatterjee', 'Mukherjee', 'Das', 'Bose', 'Malhotra']
    
    all_first_names = indian_first_names_male + indian_first_names_female
    
    all_first_names = indian_first_names_male + indian_first_names_female
    
    sql.append("-- Insert Customers")
    for i in range(1, 151):
        first_name = random.choice(all_first_names)
        last_name = random.choice(indian_last_names)
        name = f"{first_name} {last_name}"
        
        # Customer segments: VIP (15%), Regular (40%), Occasional (45%)
        rand_val = random.random()
        if rand_val < 0.15:
            segment = 'vip'
            purchase_freq = random.uniform(0.4, 0.8)  # 40-80% days buy
        elif rand_val < 0.55:
            segment = 'regular'
            purchase_freq = random.uniform(0.1, 0.25)  # 10-25% days
        else:
            segment = 'occasional'
            purchase_freq = random.uniform(0.01, 0.08)  # 1-8% days
        
        customers.append({
            'id': i,
            'segment': segment,
            'purchase_freq': purchase_freq
        })
        sql.append(f"INSERT INTO CUSTOMER (name, phone) VALUES ('{escape(name)}', '+91-{random.randint(70000,99999)}{random.randint(10000,99999)}');")
    sql.append("")

    # 5. Purchases - Build inventory with INTENTIONAL stockout scenarios
    # Track inventory per medicine
    inventory = defaultdict(int)
    
    sql.append("-- Insert Purchases")
    purchase_id_counter = 1
    
    # Generate purchases throughout the timeline
    # KEY: Create UNEVEN restocking - some medicines get insufficient stock
    purchase_dates = []
    
    # Initial heavy stocking (first 2 weeks of 2023)
    for day in range(0, 14, 2):
        purchase_dates.append(start_date + datetime.timedelta(days=day))
    
    # Periodic restocking - but UNEVEN (creates stockouts)
    current_date = start_date
    months_passed = 0
    
    while current_date <= end_date:
        # Restock every 3-6 weeks (inconsistent)
        days_to_next = random.randint(21, 42)
        current_date += datetime.timedelta(days=days_to_next)
        if current_date <= end_date:
            purchase_dates.append(current_date)
        months_passed += 1
    
    for p_date in sorted(purchase_dates):
        supplier_id = random.choice(suppliers)
        p_date_str = p_date.strftime('%Y-%m-%d %H:%M:%S')
        sql.append(f"INSERT INTO PURCHASE (supplier_id, purchase_date) VALUES ({supplier_id}, '{p_date_str}');")
        
        # Purchase 15-25 different medicines per order
        num_items = random.randint(15, 25)
        purchased_meds = random.sample(medicines, num_items)
        
        for med in purchased_meds:
            # STOCKOUT LOGIC: High-demand items get INSUFFICIENT quantity
            base_qty = med['base_demand'] * 25  # Only 25 days supply (was 30)
            
            # Top 10 high-demand medicines: randomly get even LESS stock
            if med['id'] <= 10:
                if random.random() < 0.4:  # 40% chance of under-ordering
                    base_qty = int(base_qty * random.uniform(0.4, 0.7))  # Only 40-70% of needed
            
            qty = int(base_qty * random.uniform(0.7, 1.2))
            cost = round(med['price'] * random.uniform(0.5, 0.7), 2)  # 30-50% margin
            
            inventory[med['id']] += qty
            
            sql.append(f"INSERT INTO PURCHASE_DETAILS (purchase_id, medicine_id, quantity, cost_price) VALUES ({purchase_id_counter}, {med['id']}, {qty}, {cost});")
        
        purchase_id_counter += 1
    sql.append("")

    # 6. Sales - Generate realistic sales with patterns and STOCKOUTS
    sql.append("-- Insert Sales")
    sale_id_counter = 1
    
    # Track stockout events
    stockout_events = defaultdict(int)
    sales_count = 0
    
    # Generate sales day by day
    for day_offset in range(total_days):
        current_date = start_date + datetime.timedelta(days=day_offset)
        month = current_date.month
        
        # Seasonal multipliers (Indian context)
        winter_boost = 1.9 if month in [12, 1, 2] else 1.0  # Cold/flu season
        spring_boost = 1.5 if month in [3, 4] else 1.0      # Allergy season
        monsoon_boost = 1.7 if month in [7, 8, 9] else 1.0  # Monsoon infections
        summer_boost = 1.3 if month in [5, 6] else 1.0      # Heat-related issues
        
        seasonal_factor = max(winter_boost, spring_boost, monsoon_boost, summer_boost)
        
        # Weekend reduction factor
        is_weekend = current_date.weekday() >= 5
        weekend_factor = 0.6 if is_weekend else 1.0
        
        # Determine how many customers buy today
        base_daily_customers = 18  # Slightly higher for 3+ years
        daily_customers = int(base_daily_customers * weekend_factor * random.uniform(0.7, 1.3))
        
        # Each customer segment has probability to buy today
        buying_customers = []
        for cust in customers:
            if random.random() < cust['purchase_freq'] * weekend_factor:
                buying_customers.append(cust)
        
        # Take top N by random shuffle
        random.shuffle(buying_customers)
        buying_customers = buying_customers[:daily_customers]
        
        for cust in buying_customers:
            # Random time during the day
            sale_time = current_date + datetime.timedelta(
                hours=random.randint(9, 20),
                minutes=random.randint(0, 59),
                seconds=random.randint(0, 59)
            )
            s_date_str = sale_time.strftime('%Y-%m-%d %H:%M:%S')
            
            sql.append(f"INSERT INTO SALES (customer_id, sale_date) VALUES ({cust['id']}, '{s_date_str}');")
            
            # VIP customers buy more items
            if cust['segment'] == 'vip':
                num_items = random.randint(3, 7)
            elif cust['segment'] == 'regular':
                num_items = random.randint(1, 4)
            else:
                num_items = random.randint(1, 2)
            
            # Select medicines based on availability and demand
            available_meds = [m for m in medicines if inventory[m['id']] > 0]
            
            if not available_meds:
                continue  # Skip if nothing in stock
            
            # Weight medicines by demand pattern
            weights = []
            for med in available_meds:
                demand = med['base_demand']
                
                # Apply seasonality (Indian context)
                if med['seasonality'] == 'winter':
                    demand *= winter_boost
                elif med['seasonality'] == 'spring':
                    demand *= spring_boost
                elif med['seasonality'] == 'monsoon':
                    demand *= monsoon_boost
                elif med['seasonality'] == 'summer':
                    demand *= summer_boost
                
                # Apply trend (over time)
                progress = day_offset / total_days
                if med['trend'] == 'up':
                    demand *= (1 + progress * 1.0)  # Up to 100% increase
                elif med['trend'] == 'down':
                    demand *= (1 - progress * 0.6)  # Up to 60% decrease
                
                weights.append(max(demand, 1))
            
            # Weighted random selection
            sold_meds = random.choices(available_meds, weights=weights, k=min(num_items, len(available_meds)))
            
            items_sold = False
            for med in sold_meds:
                # Quantity varies by segment
                if cust['segment'] == 'vip':
                    qty = random.randint(3, 8)
                else:
                    qty = random.randint(1, 4)
                
                # Check inventory
                if inventory[med['id']] >= qty:
                    inventory[med['id']] -= qty
                    sql.append(f"INSERT INTO SALES_DETAILS (sale_id, medicine_id, quantity, price) VALUES ({sale_id_counter}, {med['id']}, {qty}, {med['price']});")
                    items_sold = True
                else:
                    # STOCKOUT or partial fill
                    if inventory[med['id']] > 0:
                        # Partial fill
                        qty = inventory[med['id']]
                        inventory[med['id']] = 0
                        sql.append(f"INSERT INTO SALES_DETAILS (sale_id, medicine_id, quantity, price) VALUES ({sale_id_counter}, {med['id']}, {qty}, {med['price']});")
                        stockout_events[med['id']] += 1
                        items_sold = True
                    else:
                        # Complete stockout - record the event
                        stockout_events[med['id']] += 1
            
            if items_sold:
                sales_count += 1
            
            sale_id_counter += 1

    sql.append("")
    sql.append("-- Re-enable foreign key checks")
    sql.append("SET FOREIGN_KEY_CHECKS = 1;")
    
    # Print statistics
    print(f"-- Generated {sales_count} sales transactions over {total_days} days", file=__import__('sys').stderr)
    print(f"-- Date range: {start_date.date()} to {end_date.date()}", file=__import__('sys').stderr)
    print(f"-- Stockout events recorded for tracking", file=__import__('sys').stderr)
    
    return "\n".join(sql)

if __name__ == "__main__":
    print(generate_sql())
