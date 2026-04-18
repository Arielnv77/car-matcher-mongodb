# CarMatcher — Vehicle Search Platform with MongoDB

Full-stack vehicle search application built on a NoSQL 
document-based architecture. Designed to handle complex 
multi-filter queries at scale using MongoDB Atlas.

## What it does

Upload a vehicle dataset and get a functional search platform
with real-time filtering by price, manufacturer, model, 
fuel type, transmission, mileage and year.

## Tech Stack

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-47A248?style=flat-square&logo=mongodb&logoColor=white)
![HTML](https://img.shields.io/badge/HTML%2FJinja-E34F26?style=flat-square&logo=html5&logoColor=white)

- **Database:** MongoDB Atlas (cloud-hosted NoSQL)
- **Backend:** Python + PyMongo
- **Frontend:** HTML + Jinja2 templates
- **Data source:** Kaggle vehicle dataset (~400k records)

## Architecture Decisions

**Why MongoDB over SQL?**
Vehicle data is naturally heterogeneous — electric cars have 
different attributes than diesel trucks. A document model 
handles this flexibility without schema migrations.

**Indexing strategy designed for real query patterns:**
- Single index on `price` → range queries (under €X)
- Compound index on `manufacturer` + `model` → most frequent 
  search combination, reduces scan time significantly
- No over-indexing — write performance preserved

## Data Model

```json
{
  "manufacturer": "Toyota",
  "model": "Corolla",
  "year": 2021,
  "price": 18500,
  "fuel_type": "hybrid",
  "transmission": "automatic",
  "mileage": 32000,
  "metadata": {
    "color": "white",
    "doors": 4,
    "condition": "used"
  }
}
```

## Key Queries

```python
# Vehicles under a given price
db.vehicles.find({"price": {"$lt": 20000}})

# Filter by manufacturer
db.vehicles.find({"manufacturer": "BMW"})

# Combined filter — price range + year
db.vehicles.find({
    "price": {"$lt": 25000},
    "year": {"$gte": 2019}
})
```

## What I learned

Designing for query performance from the start — not as an 
afterthought. Choosing the right index structure before 
inserting data is the difference between a 2ms query 
and a 400ms full collection scan.

---

*Developed as part of the Advanced Information Modeling course — 
UAX Madrid*
