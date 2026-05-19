from flask import Flask, render_template, request, session, redirect, jsonify
import sqlite3
import os
from werkzeug.utils import secure_filename
import folium
import pandas as pd
import joblib
import numpy as np

# ================= LOAD FILES =================
model = joblib.load('crime_prediction_model.pkl')
label_encoder = joblib.load('crime_label_encoder.pkl')

df = pd.read_csv(
    'crime_data.csv',
    usecols=['Primary Type']
)

# ================= TOP CRIMES =================
top_crimes = df['Primary Type'].value_counts().head(5)
crime_labels = list(top_crimes.index)
crime_values = [int(x) for x in top_crimes.values]

# ================= APP =================
app = Flask(__name__)
app.secret_key = "crime_secret_key"

# ================= CREATE DEFAULT HEATMAP =================
def create_default_heatmap():
    default_map = folium.Map(
        location=[41.8781, -87.6298],
        zoom_start=10,
        control_scale=True
    )

    hotspot_locations = [
        [41.8781, -87.6298],
        [41.885, -87.622],
        [41.892, -87.635],
        [41.870, -87.650],
        [41.860, -87.620]
    ]

    for point in hotspot_locations:
        folium.CircleMarker(
            location=point,
            radius=12,
            color='red',
            fill=True,
            fill_color='red',
            fill_opacity=0.4,
            popup=f"""
            Hotspot Area<br>
            Latitude: {point[0]}<br>
            Longitude: {point[1]}
            """
        ).add_to(default_map)

    # click map to get coordinates
    default_map.add_child(folium.LatLngPopup())
    default_map.save('static/crime_hotspot_map.html')


# ================= HOME =================
@app.route('/')
def home():
    # always reset to original heatmap
    create_default_heatmap()
    return render_template(
        'index.html',
        labels=crime_labels,
        values=crime_values,
        show_prediction_map=False
    )


# ================= PREDICT =================
@app.route('/predict', methods=['POST'])
def predict():

    # ================= INPUTS =================
    latitude = float(request.form['latitude'])
    longitude = float(request.form['longitude'])
    year = float(request.form['year'])
    month = float(request.form['month'])
    day = float(request.form['day'])
    hour = float(request.form['hour'])

    # =========================================================
    # CHICAGO VALIDATION
    # =========================================================
    CHICAGO_LAT_MIN = 41.6000
    CHICAGO_LAT_MAX = 42.0500
    CHICAGO_LON_MIN = -87.9400
    CHICAGO_LON_MAX = -87.5000

    if not (
        CHICAGO_LAT_MIN <= latitude <= CHICAGO_LAT_MAX and
        CHICAGO_LON_MIN <= longitude <= CHICAGO_LON_MAX
    ):
        return render_template(
            'index.html',
            prediction_text="""
            ERROR: Coordinates are outside Chicago boundaries.
            Please enter valid Chicago coordinates.
            """,
            confidence=0,
            labels=crime_labels,
            values=crime_values
        )

    # =========================================================
    # AUTO DETECT DISTRICT
    # =========================================================
    if latitude >= 41.880 and longitude >= -87.65:
        district = 1
    elif latitude >= 41.850 and longitude >= -87.70:
        district = 2
    elif latitude >= 41.820:
        district = 3
    elif latitude >= 41.780:
        district = 4
    else:
        district = 5

    # =========================================================
    # ML FEATURES
    # =========================================================
    features = np.array([[district, latitude, longitude, year, month, day, hour]])

    # =========================================================
    # PREDICTION
    # =========================================================
    prediction = model.predict(features)
    probability = model.predict_proba(features)
    confidence = round(np.max(probability) * 100, 2)
    crime_type = label_encoder.inverse_transform(prediction)

    # =========================================================
    # CREATE ORIGINAL HEATMAP
    # =========================================================
    heatmap_map = folium.Map(
        location=[41.8781, -87.6298],
        zoom_start=10,
        control_scale=True
    )

    hotspot_locations = [
        [41.8781, -87.6298],
        [41.885, -87.622],
        [41.892, -87.635],
        [41.870, -87.650],
        [41.860, -87.620]
    ]

    for point in hotspot_locations:
        folium.CircleMarker(
            location=point,
            radius=12,
            color='red',
            fill=True,
            fill_color='red',
            fill_opacity=0.4
        ).add_to(heatmap_map)

    heatmap_map.add_child(folium.LatLngPopup())
    heatmap_map.save('static/crime_hotspot_map.html')

    # =========================================================
    # CREATE PREDICTION MAP
    # =========================================================
    prediction_map = folium.Map(
        location=[latitude, longitude],
        zoom_start=15,
        control_scale=True
    )

    folium.CircleMarker(
        location=[latitude, longitude],
        radius=20,
        color='red',
        fill=True,
        fill_color='red',
        fill_opacity=0.6,
        popup=f"""
        <b>Predicted Crime:</b> {crime_type[0]}<br>
        <b>District:</b> {district}<br>
        <b>Latitude:</b> {latitude}<br>
        <b>Longitude:</b> {longitude}
        """
    ).add_to(prediction_map)

    prediction_map.add_child(folium.LatLngPopup())

    folium.Marker(
        [latitude, longitude],
        popup=f"""
        Crime: {crime_type[0]}<br>
        District: {district}<br>
        Latitude: {latitude}<br>
        Longitude: {longitude}
        """,
        tooltip="Crime Prediction Area"
    ).add_to(prediction_map)

    prediction_map.get_root().html.add_child(
        folium.Element("<script>window.map = map;</script>")
    )

    prediction_map.save('static/prediction_map.html')

    # =========================================================
    # RETURN PAGE
    # =========================================================
    return render_template(
        'index.html',
        prediction_text=f'Predicted Crime Type: {crime_type[0]} | District: {district}',
        confidence=confidence,
        labels=crime_labels,
        values=crime_values
    )


# ================= MAP CLICK PREDICTION API =================
@app.route('/map_predict', methods=['POST'])
def map_predict():

    data = request.json
    latitude = float(data['latitude'])
    longitude = float(data['longitude'])

    # auto date/time values
    year = 2026
    month = 5
    day = 18
    hour = 12

    # =========================================================
    # CHICAGO VALIDATION
    # =========================================================
    CHICAGO_LAT_MIN = 41.6000
    CHICAGO_LAT_MAX = 42.0500
    CHICAGO_LON_MIN = -87.9400
    CHICAGO_LON_MAX = -87.5000

    if not (
        CHICAGO_LAT_MIN <= latitude <= CHICAGO_LAT_MAX and
        CHICAGO_LON_MIN <= longitude <= CHICAGO_LON_MAX
    ):
        return {"error": "Outside Chicago boundaries"}

    # =========================================================
    # AUTO DISTRICT DETECTION
    # =========================================================
    if latitude >= 41.880 and longitude >= -87.65:
        district = 1
    elif latitude >= 41.850 and longitude >= -87.70:
        district = 2
    elif latitude >= 41.820:
        district = 3
    elif latitude >= 41.780:
        district = 4
    else:
        district = 5

    # =========================================================
    # ML FEATURES
    # =========================================================
    features = np.array([[district, latitude, longitude, year, month, day, hour]])

    # =========================================================
    # PREDICTION
    # =========================================================
    prediction = model.predict(features)
    probability = model.predict_proba(features)
    confidence = round(np.max(probability) * 100, 2)
    crime_type = label_encoder.inverse_transform(prediction)

    # =========================================================
    # CREATE PREDICTION MAP
    # =========================================================
    prediction_map = folium.Map(
        location=[latitude, longitude],
        zoom_start=15,
        control_scale=True
    )

    folium.CircleMarker(
        location=[latitude, longitude],
        radius=20,
        color='red',
        fill=True,
        fill_color='red',
        fill_opacity=0.6,
        popup=f"""
        <b>Crime:</b> {crime_type[0]}<br>
        <b>District:</b> {district}<br>
        <b>Confidence:</b> {confidence}%<br>
        <b>Latitude:</b> {latitude}<br>
        <b>Longitude:</b> {longitude}
        """
    ).add_to(prediction_map)

    prediction_map.add_child(folium.LatLngPopup())

    prediction_map.get_root().html.add_child(
        folium.Element("<script>window.map = map;</script>")
    )

    prediction_map.save('static/prediction_map.html')

    # =========================================================
    # RETURN JSON
    # =========================================================
    return {
        "crime": crime_type[0],
        "confidence": confidence,
        "district": district,
        "latitude": latitude,
        "longitude": longitude
    }



UPLOAD_FOLDER = "static/images"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# ================= DB INIT =================
def init_db():
    conn = sqlite3.connect("crime_database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS criminals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        crime TEXT,
        location TEXT,
        status TEXT,
        year_caught TEXT,
        punishment TEXT,
        current_prison TEXT,
        photo TEXT
    )
    """)

    # default data
    cursor.execute("SELECT COUNT(*) FROM criminals")
    count = cursor.fetchone()[0]

    if count == 0:
        cursor.executemany("""
        INSERT INTO criminals (
            name, crime, location, status,
            year_caught, punishment, current_prison, photo
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            ("John Doe", "Robbery", "Mumbai", "Arrested", "2022", "5 Years", "Arthur Road Jail", "c1.jpg"),
            ("Mike Ross", "Fraud", "Delhi", "Wanted", "2023", "Under Trial", "Unknown", "c2.jpg"),
            ("Sarah Khan", "Cyber Crime", "Pune", "Arrested", "2024", "3 Years", "Yerwada Jail", "c3.jpg")
        ])

    conn.commit()
    conn.close()


init_db()


# ================= LOGIN =================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if request.form['username'] == "admin" and request.form['password'] == "admin123":
            session['user'] = "admin"
            return redirect('/criminals')
        return render_template("login.html", error="Invalid credentials")

    return render_template("login.html")




# ================= CRIMINAL DASHBOARD =================
@app.route('/criminals')
def criminals():
    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect("crime_database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM criminals")
    data = cursor.fetchall()

    # REAL chart data
    cursor.execute("SELECT crime, COUNT(*) FROM criminals GROUP BY crime")
    chart_data = cursor.fetchall()

    labels = [row[0] for row in chart_data]
    values = [row[1] for row in chart_data]
    print("LABELS:", labels)
    print("VALUES:", values)

    conn.close()

    return render_template(
        "criminal_dashboard.html",
        criminals=data,
        labels=labels,
        values=values
    )


# ================= ADD CRIMINAL =================
@app.route('/add_criminal', methods=['POST'])
def add_criminal():

    if 'user' not in session:
        return redirect('/login')

    try:
        file = request.files['photo']
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        conn = sqlite3.connect("crime_database.db")
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO criminals (
                name, crime, location, status,
                year_caught, punishment, current_prison, photo
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            request.form['name'],
            request.form['crime'],
            request.form['location'],
            request.form['status'],
            request.form['year_caught'],
            request.form['punishment'],
            request.form['current_prison'],
            filename
        ))

        conn.commit()
        conn.close()

        print("✔ Criminal Added Successfully")

    except Exception as e:
        print("❌ DB ERROR:", e)

    return redirect('/criminals')


# ================= VIEW =================
@app.route('/criminal/<int:id>')
def view_criminal(id):
    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect("crime_database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM criminals WHERE id=?", (id,))
    criminal = cursor.fetchone()

    conn.close()

    if not criminal:
        return "Criminal not found"

    return render_template("criminal_details.html", criminal=criminal)


# ================= DELETE =================
@app.route('/delete_criminal/<int:id>')
def delete_criminal(id):
    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect("crime_database.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM criminals WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect('/criminals')


# ================= LOGOUT =================
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


if __name__ == "__main__":
    app.run(debug=True)