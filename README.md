# 🚗 Vehicle Analytics System

A computer vision-based Vehicle Analytics System that detects, tracks, and analyzes vehicles from video footage using YOLO and OpenCV. The application identifies vehicle types, classifies vehicle colours, detects movement directions, and stores vehicle detection events in a PostgreSQL database.

The system also provides an interactive web dashboard built with React to visualize vehicle statistics and recent detection records.

## 📌 Project Overview

The Vehicle Analytics System is designed to automate vehicle monitoring and traffic analysis using computer vision.

It processes video footage, detects vehicles, tracks their movement, identifies their characteristics, and stores the collected information for further analysis.

## ✨ Key Features

- **Vehicle Detection:** Detects vehicles using YOLO.
- **Vehicle Tracking:** Tracks detected vehicles across video frames.
- **Vehicle Classification:** Identifies vehicle categories such as cars and trucks.
- **Colour Detection:** Identifies vehicle colours.
- **Direction Detection:** Detects upward and downward vehicle movement.
- **Database Integration:** Stores vehicle events in PostgreSQL.
- **Analytics Dashboard:** Displays vehicle statistics and distributions.
- **Automatic Dashboard Updates:** Refreshes dashboard data periodically.
- **Recent Records:** Displays recent vehicle detection events.
- **Search and Filtering:** Search vehicle records and filter by direction.

## 🛠️ Technologies Used

### Frontend
- React.js
- JavaScript
- HTML5
- CSS3
- Vite

### Backend
- Python
- FastAPI
- OpenCV
- YOLO

### Database
- PostgreSQL

### Tools
- Docker Desktop
- Visual Studio Code
- Git
- GitHub

## 🏗️ System Architecture

The application follows this workflow:

1. Input video is processed by the vehicle detection module.
2. YOLO detects vehicles in video frames.
3. OpenCV helps process frames and track vehicles.
4. Vehicle type and colour information are identified.
5. Vehicle movement direction is detected.
6. Detection events are stored in PostgreSQL.
7. FastAPI provides data through REST API endpoints.
8. React displays the analytics on the dashboard.

## 📊 Dashboard Features

The dashboard provides:

- Total vehicle count
- Upward vehicle count
- Downward vehicle count
- Vehicle type distribution
- Vehicle colour distribution
- Recent vehicle detection records
- Search and direction filters

## 🗄️ Database

**Database:** PostgreSQL

**Main Table:** `vehicle_events`

The database stores vehicle detection information, including:

- Event ID
- Vehicle ID
- Vehicle type
- Vehicle colour
- Event timestamp
- Movement direction

## 🔗 API Endpoints

| Endpoint | Description |
|---|---|
| `/api/summary` | Provides overall vehicle statistics |
| `/api/colors` | Provides vehicle colour statistics |
| `/api/types` | Provides vehicle type statistics |
| `/api/recent` | Returns recent vehicle detection records |

### API Documentation

FastAPI Swagger documentation:

`http://127.0.0.1:8000/docs`

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/VaishnaviSuryawanshi30/VehicleAnalytics.git
cd VehicleAnalytics
```

### 2. Backend Setup

Create a Python virtual environment:

```bash
python -m venv venv
```

Activate the environment in Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install the required Python dependencies:

```bash
pip install -r requirements.txt
```

Configure PostgreSQL and the backend database connection using your local configuration.

Start the FastAPI backend:

```bash
python -m uvicorn backend.main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local frontend URL displayed in the terminal. Usually:

`http://localhost:5173`

## 🐳 Docker Database

PostgreSQL is configured to run using Docker.

Docker Desktop can be used to manage the PostgreSQL container and access the database.

To view vehicle records, connect to the PostgreSQL database and execute:

```sql
SELECT * FROM vehicle_events;
```

## 🚀 Future Enhancements

- Multiple camera support
- Advanced traffic monitoring
- Vehicle speed estimation
- Traffic density analysis
- Exportable analytical reports
- Enhanced dashboard visualizations

## 👩‍💻 Author

**Vaishnavi Suryawanshi**

GitHub: [VaishnaviSuryawanshi30](https://github.com/VaishnaviSuryawanshi30)

---

*Vehicle Analytics System – Computer Vision-Based Vehicle Detection and Monitoring.*
