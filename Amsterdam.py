import geopandas as gpd
import folium
import folium.plugins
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
    lines(m)
    stations(m)

    #Add location request
    folium.plugins.LocateControl(auto_start=False).add_to(m)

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
            'fillColor': '#333333',  
            'color': 'black',        
            'fillOpacity': 0.6  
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
            'weight': 1
        },
        tooltip=folium.GeoJsonTooltip(
            fields = ['Stadsdeel'],
            aliases=['District:'],
        ),
        show=True
    ).add_to(m)

    # 2. Areas
    Gebieden = Gebieden.reset_index()
    folium.GeoJson(
        Gebieden,
        name="Areas",
        style_function=lambda x: {
            'fillColor': 'transparent',
            'color': 'black',
            'weight': 1
        },
        tooltip=folium.GeoJsonTooltip(
            fields = ['Gebied'],
            aliases=['Area:'],
        ),
        show = False
    ).add_to(m)

    #3. Neighborhoods
    Wijken = Wijken.reset_index()
    folium.GeoJson(
        Wijken,
        name="Neighborhoods",
        style_function=lambda x: {
            'fillColor': 'transparent',
            'color': 'black',
            'weight': 1
        },
        tooltip=folium.GeoJsonTooltip(
            fields = ['Wijk'],
            aliases=['Neighborhoods'],
        ),
        show=False
    ).add_to(m) 

def lines(m):
    line_Data = gpd.read_file(
        "https://maps.amsterdam.nl/open_geodata/geojson_lnglat.php?KAARTLAAG=TRAMMETRO_LIJNEN_2025&THEMA=trammetro"
        )

    #Group tram and metro data
    tram = line_Data[line_Data['Modaliteit']=='Tram']
    metro = line_Data[line_Data['Modaliteit']=='Metro']

    folium.GeoJson(
        tram,
        name="Tram Lines",
        style_function=lambda feature: {
        'color': '#FF0000',
        'weight': 3,         
        'opacity': 1
        },
        # 'Lijn' usually contains the line number (e.g., 50, 51, 52)
        tooltip=folium.GeoJsonTooltip(fields=['Lijn'], aliases=['Tram Line:'])
    ).add_to(m)

    folium.GeoJson(
        metro,
        name="Metro Lines",
        style_function=lambda feature: {
        'color': "#0022FF",  
        'weight': 3,         
        'opacity': 1
        },
        tooltip=folium.GeoJsonTooltip(fields=['Lijn'], aliases=['Metro Line:'])
    ).add_to(m)

def stations(m):

    station_data = gpd.read_file("https://maps.amsterdam.nl/open_geodata/geojson_lnglat.php?KAARTLAAG=TRAMMETRO_PUNTEN_2025&THEMA=trammetro")
    metro = station_data[station_data['Modaliteit'] == 'Metro']
    tram = station_data[station_data['Modaliteit'] == 'Tram']


    # plop hiding zones
    station_meter = station_data.to_crs(epsg=28992)
    station_buffers = station_meter.copy()
    station_buffers.geometry = station_buffers.geometry.buffer(250)
    station_buffers = station_buffers.to_crs(epsg=4326)

    folium.GeoJson(
        station_buffers,
        name="Hiding Zones",
        style_function=lambda feature: {
            'fillColor': "#A0A0A0", 
            'color': '#A0A0A0',
            'weight': 0.5,              
            'fillOpacity': 0.3     
        },
        show=False # Set to True if you want it on by default
    ).add_to(m)

    #plop icon of tram stations
    folium.GeoJson(
        tram,
        name = "Tram Stations",
        marker=folium.Marker(
            icon=folium.Icon(
                color ='red',
                icon='train-tram', 
                prefix='fa',)
        ),
        tooltip= folium.GeoJsonTooltip(fields=['Naam'], aliases=['']),
        show =False
    ).add_to(m)

        #plop metro stations
    folium.GeoJson(
        metro,
        name = "Metro Stations",
        marker=folium.Marker(
            icon=folium.Icon(
                color ='darkblue',
                icon='subway', 
                prefix='fa',)
        ),
        tooltip= folium.GeoJsonTooltip(fields=['Naam'], aliases=['']),
        show =False
    ).add_to(m)




    


if __name__ == "__main__":
    main()