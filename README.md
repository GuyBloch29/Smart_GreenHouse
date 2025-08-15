# 🌱 Smart Greenhouse IoT

מערכת **Smart Greenhouse IoT** לניטור ושליטה על חממה חכמה.  
כוללת:
- אמולטורים של חיישנים ומפעילים (Sensors & Actuators)
- Data Manager לאיסוף ועיבוד נתונים
- GUI להצגת גרפים והתראות
- בסיס נתונים MongoDB ו־MQTT Broker (Mosquitto) ב־Docker

---

## 📦 הפעלה עם Docker

### 1️⃣ דרישות מקדימות
- התקנת [Docker Desktop](https://www.docker.com/products/docker-desktop/) עם תמיכה ב־WSL 2 (בלינוקס מספיק Docker Engine).
- התקנת [Docker Compose](https://docs.docker.com/compose/).
הורדת הפרוייקט:
```bash
git clone https://github.com/GuyBloch29/Smart_GreenHouse

cd Smart_GreenHouse


```
---

### 2️⃣ בנייה והרצה
בתיקיית הפרויקט:
```bash
docker compose up -d --build
```

---

### 3️⃣ בדיקת סטטוס
```bash
docker compose ps
```
כל השירותים אמורים להיות במצב `Up`.

---

### 4️⃣ גישה לממשקים

- **📊 דשבורד ראשי**:  
  [http://localhost:5001](http://localhost:5001)  

- **⌨ הזנת נתונים ידנית (Manual UI)**:  
  [http://localhost:5001/manual](http://localhost:5001/manual)  

- **🗄 ממשק Mongo Express**:  
  [http://localhost:8081](http://localhost:8081)  

---

### 5️⃣ עצירת המערכת
```bash
docker compose down
```

---

## 🛠 מבנה הפרויקט
```
smart-greenhouse/
├── emulators/         # קבצי אמולטורים לחיישנים ומפעילים
│   ├── actuators/     # מפעילים (כפתור חירום, חוגה)
│   ├── relays/        # בקרי ממסר
│   └── sensors/       # חיישני טמפ', לחות ואור
├── gui/               # קוד ה-GUI (Flask + HTML/JS/CSS)
├── docker-compose.yml # הגדרות Docker לכל המערכת
├── Dockerfile         # בניית קונטיינרים מותאמים
├── mosquitto.conf     # הגדרות MQTT Broker
└── requirements.txt   # ספריות Python
```

---

## 📌 הערות
- כל השירותים (Mosquitto, MongoDB, Mongo Express, GUI, Data Manager, אמולטורים) רצים אוטומטית ב־Docker.
- אין צורך להגדיר קובץ `.env` בהרצה עם Docker – כל ההגדרות משולבות בקבצי ה־compose.

---
