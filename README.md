# Distributed API Gateway with JWT Authentication & Rate Limiting

## Overview

This project is a Distributed API Gateway built using FastAPI that serves as a central entry point for multiple backend services. It provides authentication, rate limiting, request routing, logging, and error handling for microservice-based applications.

## Features

- JWT Authentication
- API Key Validation
- Redis-Based Rate Limiting
- Request Routing to Multiple Services
- Asynchronous Communication using HTTPX
- Centralized Logging
- Correlation ID Tracking
- Exception Handling
- Microservices Architecture

## Tech Stack

- Python
- FastAPI
- Uvicorn
- Redis
- HTTPX
- PyJWT
- Postman
- Git & GitHub

## Project Structure

```text
distributed-api-gateway/
│
├── gateway/
│   └── main.py
│
├── services/
│   ├── user_service.py
│   ├── order_service.py
│   └── generate_jwt.py
│
├── requirements.txt
└── README.md
