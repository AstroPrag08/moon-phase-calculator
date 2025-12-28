import os
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory
import math
import pandas as pd

app = Flask(__name__)

# Folder where the pre-generated moon phase images are stored
MOON_IMAGES_DIR = os.path.join(os.path.dirname(__file__), 'static/images')

# Map the moon age (0 to 29) to image filenames 1.jpg to 29.jpg
MOON_PHASES_IMAGES = {i: f"{i}.jpg" for i in range(1, 30)}

def calculate_moon_phase_name(age_of_moon):
    """Return the corresponding moon phase name for each day."""
    day_of_cycle = int(age_of_moon)
    if day_of_cycle == 0:
        return "New Moon"
    elif 0 < day_of_cycle <= 7:
        return f"Waning Crescent {day_of_cycle}"
    elif 7 < day_of_cycle <= 14:
        return f"First Quarter {day_of_cycle - 7}"
    elif 14 < day_of_cycle <= 21:
        return f"Waxing Crescent {day_of_cycle - 14}"
    elif 21 < day_of_cycle < 30:
        return f"Waxing Crescent {day_of_cycle - 21}"
    elif day_of_cycle == 29:
        return "Full Moon"
    return "Unknown"

def calculate_moon_phase(date):
    """Calculate the moon phase for the given date and return its image path."""
    base_date = datetime(2000, 1, 6)  # Known New Moon date
    delta_days = (date - base_date).days

    # Calculate the age of the moon
    age_of_moon = (delta_days % 29.53)

    # Calculate the day of the moon's cycle, rounding to the nearest whole day
    day_of_cycle = int(round(age_of_moon))

    # Determine the corresponding moon phase name
    phase_name = calculate_moon_phase_name(age_of_moon)

    # Map the phase name to the corresponding image
    moon_image_filename = MOON_PHASES_IMAGES.get(day_of_cycle, "1.jpg")  # Default to 1.jpg if not found

    # Build the URL for the image
    image_url = f'/static/images/{moon_image_filename}'

    # Return the phase details along with the image URL
    return {
        "phase": phase_name,
        "age_of_moon": age_of_moon,
        "image_url": image_url
    }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/calculate_moon_phase', methods=['POST'])
def calculate_moon_phase_api():
    try:
        data = request.get_json()
        date_str = data['date']
        date_obj = datetime.strptime(date_str, '%Y-%m-%d')

        result = calculate_moon_phase(date_obj)
        return jsonify(result)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 400

@app.route('/api/export_moon_phases', methods=['POST'])
def export_moon_phases():
    # Exporting moon phases data between a given start and end date as CSV
    data = request.get_json()
    start_date = datetime.strptime(data['start_date'], '%Y-%m-%d')
    end_date = datetime.strptime(data['end_date'], '%Y-%m-%d')

    date_range = pd.date_range(start=start_date, end=end_date)
    moon_phases = []

    for date in date_range:
        phase_data = calculate_moon_phase(date)
        moon_phases.append({
            "Date": date.strftime('%Y-%m-%d'),
            "Phase": phase_data['phase'],
            "Age": phase_data['age_of_moon'],
            "Image URL": phase_data['image_url']
        })
    
    df = pd.DataFrame(moon_phases)
    csv_filename = os.path.join(MOON_IMAGES_DIR, 'moon_phases.csv')
    df.to_csv(csv_filename, index=False)
    
    return send_from_directory(MOON_IMAGES_DIR, 'moon_phases.csv', as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
