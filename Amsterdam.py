import geopandas as gpd
import folium
from shapely.geometry import Polygon
import requests
import json

def main():
    #initalize map titles
    m = folium.Map(location=(52.36005747306607, 4.8852221830161575),
        zoom_start = 11.5,
        #min_zoom=12,
        #max_zoom=20,
        control_scale=True  
    )
    folium.TileLayer(
        tiles= 'cartodb positron',
        min_zoom=12,
        max_zoom=20,
    ).add_to(m)
    cartonDB = 'https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png'
    folium.TileLayer(
        tiles= cartonDB,
	    attr= '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
	    name = 'cartonDB',
        subdomains= 'abcd',
        min_zoom=12,
        max_zoom=20,
    ).add_to(m)

    districts(m)


    #Add layer control
    folium.LayerControl().add_to(m)

    #map generation
    print("sucessfully generated map")
    file_name = 'E:\TUE\Projects\Jet-Lag-Amsterdam\Amsterdam'
    m.save(file_name + '.html')

def districts(m):

    # read amsterdam distrcits data
    district_data = gpd.read_file(
        "https://maps.amsterdam.nl/open_geodata/geojson_lnglat.php?KAARTLAAG=INDELING_BUURT&THEMA=gebiedsindeling"
    )

    #Group subdivided district data
    Stadsdeel = district_data.dissolve(by='Stadsdeel')
    Gebieden = district_data.dissolve(by='Gebied')
    Wijken = district_data.dissolve(by='Wijk')

    world_border = [[-180, -90], [-180, 90], [180, 90], [180, -90], [-180, -90]]
    
    #Create darken effect on all areas outside amsterdam
    world_poly = Polygon(world_border)
    world_gdf = gpd.GeoDataFrame(index=[0], crs='epsg:4326', geometry=[world_poly])
    mask_gdf = gpd.overlay(world_gdf, Stadsdeel, how='difference')

    folium.GeoJson(
        mask_gdf,
        name="Map Mask",
        style_function=lambda x: {
            'fillColor': '#333333',  # Hex code for dark gray
            'color': 'black',         # No border on the mask itself
            'fillOpacity': 0.6       # Adjust for darker/lighter masking
        },
        control=False # Keeps it from being toggled off in the layer control
    ).add_to(m)
    
    # Add district boundaries to the map as differnt layers
    # 1. Districts
    Stadsdeel = Stadsdeel.reset_index()
    folium.GeoJson(
        Stadsdeel,
        name="Districts",
        style_function=lambda x: {
            'fillColor': 'transparent',
            'color': 'black',
            'weight': 2
        },
        tooltip=folium.GeoJsonTooltip(
            fields = ['Stadsdeel'],
            aliases=['District:'],
        ),
        show=False
    ).add_to(m)

    # 2. Areas
    Gebieden = Gebieden.reset_index()
    folium.GeoJson(
        Gebieden,
        name="Areas",
        style_function=lambda x: {
            'fillColor': 'transparent',
            'color': 'black',
            'weight': 2
        },
        tooltip=folium.GeoJsonTooltip(
            fields = ['Gebied'],
            aliases=['Area:'],
        ),
    ).add_to(m)

    #3. Neighborhoods
    Wijken = Wijken.reset_index()
    folium.GeoJson(
        Wijken,
        name="Neighborhoods",
        style_function=lambda x: {
            'fillColor': 'transparent',
            'color': 'black',
            'weight': 2
        },
        tooltip=folium.GeoJsonTooltip(
            fields = ['Wijk'],
            aliases=['Neighborhoods'],
        ),
        show=False
    ).add_to(m) 


if __name__ == "__main__":
    main()