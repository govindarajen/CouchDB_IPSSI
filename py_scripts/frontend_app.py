# frontend_app.py
import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import json

API_URL = "http://localhost:8000"

def fetch_movies():
    try:
        res = requests.get(f"{API_URL}/documents/")
        data = res.json()
        
        # Handle both list and dictionary responses
        documents = []
        if isinstance(data, dict) and data.get("success") and data.get("data"):
            documents = data["data"]
        elif isinstance(data, list):
            documents = data
        
        if documents:
            # Convert list of documents to DataFrame
            df = pd.DataFrame(documents)
            
            # Initialize required columns with default values
            df["year"] = None
            df["genre"] = "Unknown"
            
            # Safely extract year from release_year field
            if "release_year" in df.columns:
                df["year"] = pd.to_numeric(df["release_year"], errors="coerce")
            elif "year" in df.columns:
                df["year"] = pd.to_numeric(df["year"], errors="coerce")
            
            # Fill missing years with a default value
            df["year"] = df["year"].fillna(2000)
            
            # Safely extract genre from listed_in field
            if "listed_in" in df.columns:
                df["genre"] = df["listed_in"].str.split(",").str[0].fillna("Unknown")
            
            # Clean country field
            df["country"] = df.get("country", "Unknown")
            df["country"] = df["country"].fillna("Unknown")
            
            # Ensure all required columns exist
            required_columns = ["title", "director", "rating", "duration", "description"]
            for col in required_columns:
                if col not in df.columns:
                    df[col] = "Not specified"
            
            # Select and return relevant columns
            columns = ["title", "year", "country", "genre", "director", 
                      "rating", "duration", "description"]
            return df[columns]
        else:
            st.error("No data received from API")
            return pd.DataFrame(columns=["title", "year", "country", "genre", 
                                       "director", "rating", "duration", "description"])
    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to the API server. Please make sure it's running on localhost:8000")
        return pd.DataFrame()
    except Exception as e:
        st.error(f"Error: {str(e)}")
        return pd.DataFrame()

# Configure page layout
st.set_page_config(layout="wide", page_title="Movie Database App")

# Sidebar navigation
page = st.sidebar.selectbox(
    "Navigation", 
    ["Accueil", "CRUD Operations", "Analyses", "Database Stats"]
)

if page == "Accueil":
    st.title("📽️ Movie Database Dashboard")
    
    # Fetch data
    df = fetch_movies()
    
    if not df.empty:
        # Filters
        col1, col2, col3 = st.columns(3)
        with col1:
            countries = st.multiselect(
                "Pays", 
                options=sorted(df["country"].unique()),
                default=None
            )
        with col2:
            min_year = int(df["year"].min())
            max_year = int(df["year"].max())
            years = st.slider(
                "Année", 
                min_value=min_year,
                max_value=max_year,
                value=(min_year, max_year)
            )
        with col3:
            genres = st.multiselect(
                "Genre",
                options=sorted(df["genre"].unique()),
                default=None
            )
        
        # Apply filters
        filtered_df = df.copy()
        if countries:
            filtered_df = filtered_df[filtered_df["country"].isin(countries)]
        if genres:
            filtered_df = filtered_df[filtered_df["genre"].isin(genres)]
        filtered_df = filtered_df[filtered_df["year"].between(years[0], years[1])]
        
        # Display movie count
        st.markdown(f"### Total films: {len(filtered_df)}")
        
        # Display charts
        col1, col2 = st.columns(2)
        with col1:
            genre_counts = filtered_df["genre"].value_counts().head(10)
            fig = px.bar(
                genre_counts, 
                title="Top 10 Genres",
                labels={"value": "Nombre de films", "index": "Genre"}
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            country_counts = filtered_df["country"].value_counts().head(10)
            fig = px.pie(
                values=country_counts.values,
                names=country_counts.index,
                title="Top 10 Pays Producteurs"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Timeline
        yearly_counts = filtered_df.groupby("year").size()
        fig = px.line(
            yearly_counts, 
            title="Évolution temporelle",
            labels={"value": "Nombre de films", "index": "Année"}
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Display movie list
        st.markdown("### Liste des films")
        for _, movie in filtered_df.iterrows():
            with st.expander(f"{movie['title']} ({movie['year']})"):
                st.write(f"**Réalisateur:** {movie['director']}")
                st.write(f"**Genre:** {movie['genre']}")
                st.write(f"**Pays:** {movie['country']}")
                st.write(f"**Classification:** {movie['rating']}")
                st.write(f"**Durée:** {movie['duration']}")
                st.write(f"**Description:** {movie['description']}")
    else:
        st.warning("No data available. Please check the API connection.")

elif page == "CRUD Operations":
    st.title("CRUD Operations")
    
    tab1, tab2 = st.tabs(["Voir/Supprimer", "Ajouter/Modifier"])
    
    with tab1:
        doc_id = st.text_input("ID du document")
        if st.button("Lire Document"):
            if doc_id:
                res = requests.get(f"{API_URL}/documents/{doc_id}")
                st.json(res.json())
        
        if st.button("Supprimer Document"):
            if doc_id:
                res = requests.delete(f"{API_URL}/documents/{doc_id}")
                st.json(res.json())
    
    with tab2:
        new_doc = st.text_area("Nouveau document JSON")
        if st.button("Créer/Modifier Document"):
            if new_doc:
                try:
                    doc_dict = eval(new_doc)
                    res = requests.post(f"{API_URL}/documents", json=doc_dict)
                    st.json(res.json())
                except Exception as e:
                    st.error(str(e))

elif page == "Analyses":
    st.title("Analyses Détaillées")
    
    df = fetch_movies()
    
    analysis_type = st.selectbox(
        "Type d'analyse",
        ["Tendances temporelles", "Comparaisons par genre", "Analyse géographique"]
    )
    
    if analysis_type == "Tendances temporelles":
        fig = px.line(df.groupby("year").size(), title="Évolution du nombre de films")
        st.plotly_chart(fig)
    
    elif analysis_type == "Comparaisons par genre":
        fig = px.bar(df["genre"].value_counts(), title="Distribution des genres")
        st.plotly_chart(fig)
    
    elif analysis_type == "Analyse géographique":
        fig = px.choropleth(df.groupby("country").size(), title="Production par pays")
        st.plotly_chart(fig)

elif page == "Database Stats":
    st.title("📊 Statistiques de la base")
    if st.button("Voir Stats"):
        res = requests.get(f"{API_URL}/stats")
        st.json(res.json())
    
    # File upload section
    st.header("Import CSV / JSON")
    uploaded_file = st.file_uploader("Choisir un fichier CSV ou JSON", type=["csv", "json"])
    if uploaded_file:
        if uploaded_file.name.endswith(".csv"):
            res = requests.post(f"{API_URL}/import/csv", files={"file": uploaded_file})
        else:
            res = requests.post(f"{API_URL}/import/json", files={"file": uploaded_file})
        st.json(res.json())
