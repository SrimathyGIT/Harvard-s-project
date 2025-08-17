import streamlit as st
from streamlit_option_menu import option_menu
import requests
import mysql.connector as mysqlcon
import pandas as pd
#### connect my sql


connection = mysqlcon.connect(
    host='localhost',
    user='root',
    password='124@Srimathy'
)
cursor = connection.cursor()
# 1️⃣ Create database
cursor.execute("CREATE DATABASE IF NOT EXISTS museum_db;")
cursor.execute("USE museum_db;")
# 2️⃣ Create metadata table
def create_table():

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS metadata (
        id INT PRIMARY KEY,
        title VARCHAR(255),
        culture VARCHAR(255),
        period VARCHAR(255),
        century VARCHAR(255),
        medium VARCHAR(255),
        dimensions TEXT,
        description TEXT,
        department VARCHAR(255),
        classification VARCHAR(255),
        accessionyear VARCHAR(50),
        accessionmethod VARCHAR(255));
        """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS artifact_media (
        objectid INT PRIMARY KEY,
        imagecount INT,
        mediacount INT,
        colorcount INT,
        `rank` INT,
        datebegin INT,
        dateend INT
        );
        """)

# 4️⃣ Create artifact_colors table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS artifact_colors (
        objectid INT,
        color VARCHAR(100),
        spectrum VARCHAR(100),
        hue VARCHAR(100),
        percent DECIMAL(5,2),
        css3 VARCHAR(100),
        PRIMARY KEY (objectid, color)
        );
        """)
create_table()

###Insert metadata
def insertion(metadata, artifact_media, artifact_colors):

    insert_meta = """INSERT IGNORE INTO metadata 
    (id, title, culture, period, century, medium, dimensions, description, department, classification, accessionyear, accessionmethod) 
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    insert_media = """INSERT IGNORE INTO artifact_media 
    (objectid, imagecount, mediacount, colorcount, `rank`, datebegin, dateend)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """

    insert_col = """INSERT IGNORE INTO artifact_colors 
    (objectid, color, spectrum, hue, percent, css3)
    VALUES (%s, %s, %s, %s, %s, %s)
    """

    for i in metadata:
        values1 = (
            i['id'], i['title'], i['culture'], i['period'], i['century'],
            i['medium'], i['dimensions'], i['description'], i['department'],
            i['classification'], i['accessionyear'], i['accessionmethod']
        )
        cursor.execute(insert_meta, values1)
  
    for i in artifact_media:
        values2 = (
            i['objectid'], i['imagecount'], i['mediacount'], i['colorcount'],
            i['rank'], i['datebegin'], i['dateend']
        )
        cursor.execute(insert_media, values2)

    for i in artifact_colors:
        if i['color'] is not None:
            values3 = (
                i['objectid'], i['color'], i['spectrum'],
                i['hue'], i['percent'], i['css3']
            )
            cursor.execute(insert_col, values3)

    # Commit after all inserts
    connection.commit()


##--------------------------------------------------------------------------------------------------------

# Page config
st.set_page_config(page_title="Harvard's Artifacts Collection", layout="wide")

# Title
st.markdown("<h1 style='text-align: center;'>🏛 Harvard’s Artifacts Collection</h1>", unsafe_allow_html=True)

api_key = '53a64485-2ac7-4a4b-b46d-2b44d35aa4c0'
classification_name_url = 'https://api.harvardartmuseums.org/classification'
object_url = 'https://api.harvardartmuseums.org/object'

# Step 1: Get classifications with > 2500 objects
params = {"apikey": api_key, "size": 100}
response = requests.get(classification_name_url, params)
data = response.json()

# FILTER OUT None or empty strings here
classification_names = [
    i.get("name") for i in data.get("records", []) if i.get('objectcount', 0) > 2500 and i.get("name")
]
if "selection" not in st.session_state:
    st.session_state["selection"] = "Please select"

selection = st.selectbox(
    "Select a classification:",
    options=["Please select"] + classification_names,
    index=0
)

# ---- 2) Fetch button ----
fetchbutton = st.button("Fetch Data")

# ---- 3) Menu ----
if "menu_choice" not in st.session_state:
    st.session_state["menu_choice"] = "Select your choice"
menu_choice = option_menu(
    "",
    options=["Collected_data", "Migrate to SQL","Displaying all data","SQL Query"],
    orientation="horizontal"
)
metadata = []
artifact_media = []
artifact_colors = []
# Function to fetch data

def fetch_data(classification):
    for page in range(1, 2):  # 25 pages × 100 = 2500
        resp = requests.get(
            object_url,
            params={
                "apikey": api_key,
                "classification": classification,
                "size": 100,
                "page": page
            }
        )
        info = resp.json()
        object_record = info.get("records", [])
        for obj in object_record:
            metadata.append({
                "id": obj.get("id"),
                "title": obj.get("title"),
                "culture": obj.get("culture"),
                "period": obj.get("period"),
                "century": obj.get("century"),
                "medium": obj.get("medium"),
                "dimensions": obj.get("dimensions"),
                "description": obj.get("description"),
                "department": obj.get("department"),
                "classification": obj.get("classification"),
                "accessionyear": obj.get("accessionyear"),
                "accessionmethod": obj.get("accessionmethod"),
            })
            artifact_media.append({
                "objectid": obj.get("objectid"),
                "imagecount": obj.get("imagecount"),
                "mediacount": obj.get("mediacount"),
                "colorcount": obj.get("colorcount"),
                "rank": obj.get("rank"),
                "datebegin": obj.get("datebegin"),
                "dateend": obj.get("dateend")
            })
        if "colors" in obj and obj["colors"]:
            for color in obj["colors"]:
                artifact_colors.append({
                "objectid": obj.get("objectid"),
                "color": color.get("color"),
                "spectrum": color.get("spectrum"),
                "hue": color.get("hue"),
                "percent": color.get("percent"),
                "css3": color.get("css3")
        })

    return metadata, artifact_media, artifact_colors

if fetchbutton:
    if selection == "Please select":
        st.warning("Please select a classification first.")
    else:
        with st.spinner(f"Fetching data for '{selection}'... This may take a while."):

            metadata, artifact_media, artifact_colors = fetch_data(selection)

        st.success(f"Fetched {len(metadata)} metadata,{len(artifact_media)} artifact_media and{len(artifact_colors)} artifact_colors records for '{selection}'.")

    if menu_choice == "Collected_data":
            col1, col2, col3 = st.columns(3)
            with col1:
             st.subheader("Metadata")
             st.json(metadata)
            with col2:
             st.subheader("Artifact Media")
             st.json(artifact_media)
            with col3:
             st.subheader("Color Data")
             st.json(artifact_colors)
    
    else:
        st.error("kindly check the validation selected")
            
        # ---------- Migrate to SQL ----------
if menu_choice == "Migrate to SQL":
    st.subheader("Insert the fetched data into DB")
    insert_button = st.button(F"Insert the data of '{selection}'")
    if insert_button:
        with st.spinner("Migrating to SQL..."):
            # Fetch data
            metadata, artifact_media, artifact_colors = fetch_data(selection)

            # Check if data already exists in the metadata table for this classification
            cursor.execute("""
                SELECT COUNT(*) 
                FROM metadata 
                WHERE classification = %s;
            """, (selection,))
            metadata_exists = cursor.fetchone()[0] > 0

            # Check if artifact_media already exists
            cursor.execute("""
                SELECT COUNT(*) 
                FROM artifact_media am
                JOIN metadata m ON am.objectid = m.id
                WHERE m.classification = %s;
            """, (selection,))
            artifact_media_exists = cursor.fetchone()[0] > 0

            # Check if artifact_colors already exists
            cursor.execute("""
                SELECT COUNT(*) 
                FROM artifact_colors ac
                JOIN metadata m ON ac.objectid = m.id
                WHERE m.classification = %s;
            """, (selection,))
            artifact_colors_exists = cursor.fetchone()[0] > 0

            # If data exists, show warning and display the existing data
            if metadata_exists or artifact_media_exists or artifact_colors_exists:
                st.warning("⚠️ The data already exists in the database. Displaying existing data...")

                # Display existing data
                st.subheader(f"Displaying existing data for selected'{selection}'...")
                st.divider()

                # Metadata
                st.subheader("Metadata")
                cursor.execute("SELECT * FROM metadata WHERE classification = %s", (selection,))
                result1 = cursor.fetchall()
                columns = [i[0] for i in cursor.description]
                df1 = pd.DataFrame(result1, columns=columns)
                st.dataframe(df1, use_container_width=True)

                # Artifact Media
                st.subheader("Artifact Media") 
                cursor.execute("SELECT * FROM artifact_media WHERE objectid IN (SELECT id FROM metadata WHERE classification = %s)", (selection,))
                result2 = cursor.fetchall()
                columns = [i[0] for i in cursor.description]
                df2 = pd.DataFrame(result2, columns=columns)
                st.dataframe(df2, use_container_width=True)

                # Artifact Colors
                st.subheader("Artifact Colors")
                cursor.execute("SELECT * FROM artifact_colors WHERE objectid IN (SELECT id FROM metadata WHERE classification = %s)", (selection,))
                result3 = cursor.fetchall()
                columns = [i[0] for i in cursor.description]
                df3 = pd.DataFrame(result3, columns=columns)
                st.dataframe(df3, use_container_width=True)

            else:
                # Insert the data if it doesn't already exist
                insertion(metadata, artifact_media, artifact_colors)

                st.success("✅ Data successfully inserted into the database.")

                # Display inserted data
                st.subheader(f"Displaying inserted data for selected'{selection}'...")
                st.divider()

                # Metadata
                st.subheader("Metadata")
                cursor.execute("SELECT * FROM metadata WHERE classification = %s", (selection,))
                result1 = cursor.fetchall()
                columns = [i[0] for i in cursor.description]
                df1 = pd.DataFrame(result1, columns=columns)
                st.dataframe(df1, use_container_width=True)

                # Artifact Media
                st.subheader("Artifact Media")
                cursor.execute("SELECT * FROM artifact_media WHERE objectid IN (SELECT id FROM metadata WHERE classification = %s)", (selection,))
                result2 = cursor.fetchall()
                columns = [i[0] for i in cursor.description]
                df2 = pd.DataFrame(result2, columns=columns)
                st.dataframe(df2, use_container_width=True)

                # Artifact Colors
                st.subheader("Artifact Colors")
                cursor.execute("SELECT * FROM artifact_colors WHERE objectid IN (SELECT id FROM metadata WHERE classification = %s)", (selection,))
                result3 = cursor.fetchall()
                columns = [i[0] for i in cursor.description]
                df3 = pd.DataFrame(result3, columns=columns)
                st.dataframe(df3, use_container_width=True)

if menu_choice == 'Displaying all data':

    if st.button("View"):
        
        # Fetch data and insert it into the database
        metadata, artifact_media, artifact_colors = fetch_data(selection)
        insertion(metadata, artifact_media, artifact_colors)

        st.subheader("Displaying inserted data")
        st.divider()

        # Metadata Table
        st.subheader("Metadata")
        cursor.execute("SELECT * FROM metadata")
        result1 = cursor.fetchall()
        if result1:
            columns = [i[0] for i in cursor.description]
            df1 = pd.DataFrame(result1, columns=columns)
            st.dataframe(df1, use_container_width=True)
        else:
            st.write("No data available in the Metadata table.")  # Message if no data in metadata

        st.divider()

        # Artifact Media Table
        st.subheader("Artifact Media")
        cursor.execute("SELECT * FROM artifact_media")
        result2 = cursor.fetchall()
        if result2:
            columns = [i[0] for i in cursor.description]
            df2 = pd.DataFrame(result2, columns=columns)
            st.dataframe(df2, use_container_width=True)
        else:
            st.write("No data available in the Artifact Media table.")  # Message if no data in artifact_media

        st.divider()

        # Artifact Colors Table
        st.subheader("Artifact Colors")
        cursor.execute("SELECT * FROM artifact_colors")
        result3 = cursor.fetchall()
        if result3:
            columns = [i[0] for i in cursor.description]
            df3 = pd.DataFrame(result3, columns=columns)
            st.dataframe(df3, use_container_width=True)
        else:
            st.write("No data available in the Artifact Colors table.")  # Message if no data in artifact_color


### 4 menu sql query

if menu_choice == "SQL Query":
    option = st.selectbox("Query",
        ("1.List all artifacts from the 14th century belonging to Italian culture?",
        "2.What are the unique cultures represented in the artifacts?",
        "3.List all artifacts from the Archaic Period?",
        "4.List artifact titles ordered by accession year in descending order?",
        "5.Which artifacts have more than 3 images?",
        "6.What is the average rank of all artifacts?",
        "7.Which artifacts have a higher mediacount than colorcount?",
        "8.What are all the distinct hues used in the dataset?",
        "9.What are the top 5 most used colors by frequency?",
        "10.What is the average coverage percentage for each hue?",
        "11.List artifact titles and hues for all artifacts belonging to the Byzantine culture?",
        "12.List each artifact title with its associated hues?",
        "13.Get artifact titles, cultures, and media ranks where the period is not null?"),
        index=None, placeholder="Please select the query")

    query_dict = {
        "1.List all artifacts from the 14th century belonging to Italian culture?":
            "SELECT * FROM metadata WHERE century = '14th century' AND culture = 'Italian';",
        "2.What are the unique cultures represented in the artifacts?":
            "SELECT DISTINCT culture FROM metadata;",
        "3.List all artifacts from the Archaic Period?":
            "SELECT title FROM metadata WHERE period = 'Archaic';",
        "4.List artifact titles ordered by accession year in descending order?":
            "SELECT title FROM metadata ORDER BY accessionyear DESC;",
        "5.Which artifacts have more than 3 images?":
            "SELECT m.title FROM metadata m JOIN artifact_media am ON m.id = am.objectid WHERE am.imagecount > 3;",
        "6.What is the average rank of all artifacts?":
            "SELECT AVG(rank) AS average_rank FROM artifact_media;",
        "7.Which artifacts have a higher mediacount than colorcount?":
            "SELECT m.title FROM metadata m JOIN artifact_media am ON m.id = am.objectid WHERE am.mediacount > am.colorcount;",
        "8.What are all the distinct hues used in the dataset?":
            "SELECT DISTINCT hue FROM artifact_colors;",
        "9.What are the top 5 most used colors by frequency?":
            "SELECT color, COUNT(*) AS frequency FROM artifact_colors GROUP BY color ORDER BY frequency DESC LIMIT 5;",
        "10.What is the average coverage percentage for each hue?":
            "SELECT hue, AVG(percent) AS avg_coverage_percentage FROM artifact_colors GROUP BY hue;",
        "11.List artifact titles and hues for all artifacts belonging to the Byzantine culture?":
            "SELECT m.title, ac.hue FROM metadata m JOIN artifact_colors ac ON m.id = ac.objectid WHERE m.culture = 'Byzantine';",
        "12.List each artifact title with its associated hues?":
            "SELECT m.title, ac.hue FROM metadata m JOIN artifact_colors ac ON m.id = ac.objectid;",
        "13.Get artifact titles, cultures, and media ranks where the period is not null?":
            "SELECT m.title, m.culture, am.rank FROM metadata m JOIN artifact_media am ON m.id = am.objectid WHERE m.period IS NOT NULL;"
    }

    # Retrieve the selected query
    query = query_dict.get(option)

    if query:
        cursor.execute(query)
        result = cursor.fetchall()
        if result:
            df = pd.DataFrame(result, columns=[desc[0] for desc in cursor.description])
            st.dataframe(df, use_container_width=True)
        else:
            st.write("No data found for this query.")
          