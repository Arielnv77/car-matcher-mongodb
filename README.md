# CarMatcher – MongoDB Information Modeling Project

This project focuses on advanced information modeling using a NoSQL approach with MongoDB.

## Project Overview
A vehicle dataset from Kaggle was imported into MongoDB Atlas and modeled as JSON documents.
The goal was to design a flexible, scalable data structure capable of supporting complex queries and filters for an automotive search platform.

## Technologies
- MongoDB Atlas
- NoSQL (Document-based modeling)
- Python (backend integration)
- HTML / Jinja (frontend templates)

## Data Model
Each vehicle is stored as a document including price, year, manufacturer, model, fuel type, transmission, mileage, and additional metadata.

## Indexing Strategy
- Single index on `price` for range queries
- Compound index on `manufacturer` + `model` to optimize frequent search patterns

## Example Queries
- Vehicles under a given price
- Filtering by manufacturer
- Combined filters using price and year

## Academic Context
This project was developed as part of the course **Advanced Information Modeling**.
