import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import folium
from streamlit_folium import st_folium
path=r"F:\project_2\sample_airbnb.json"
df=pd.read_json(path)

selected_data = []
for _,row in df.iterrows():
    data={
        "Name":row["name"],
        "host_id":row["host"].get("host_id") if isinstance(row["host"], dict) else None,
        "country":row["address"].get("country") if isinstance(row["address"],dict) else None,
        "suburb":row["address"].get("suburb") if isinstance(row["address"],dict) else None,
        "country_code":row["address"].get("country_code") if isinstance(row["address"],dict) else None,
        "latitude":row["address"].get("location",{}).get("coordinates",[None,None])[1]if isinstance(row["address"],dict) else None,
        "longitude":row["address"].get("location",{}).get("coordinates",[None,None])[0]if isinstance(row["address"],dict) else None,
        "availability_365":row["availability"].get("availability_365")if isinstance(row["availability"], dict) else None,
        "property_type":row["property_type"],
        "Room_type":row["room_type"],
        "minimum_night":row["minimum_nights"],
        "max_nights":row["maximum_nights"],
        "cancellation_policy":row["cancellation_policy"],
        "first_review":row["first_review"],
        "last_review":row["last_review"],
        "accommodates":row["accommodates"],
        "bedrooms":row["bedrooms"],
        "number_of_reviews":row["number_of_reviews"],
        "amenities":row["amenities"],
        "price":row["price"],
        "security_deposit":row["security_deposit"],
        "extra_people":row["extra_people"],
        "guests_included":row["guests_included"],
        "review_scores_rating":row["review_scores"].get("review_scores_rating") if isinstance(row["review_scores"], dict) else None
        
    
        
    }
    selected_data.append(data)
df_new = pd.DataFrame(selected_data)
df_new['security_deposit'].fillna(df_new['security_deposit'].mode()[0], inplace=True)
df_new["first_review"]=df_new["first_review"].fillna(method='ffill')
df_new["last_review"]=df_new["last_review"].fillna(method='ffill')
df_new["review_scores_rating"].fillna(df_new["review_scores_rating"].mode()[0],inplace=True)
df_new["bedrooms"].fillna(df_new["bedrooms"].median(), inplace=True)
df_new=df_new[df_new["suburb"]!=""]

#st.dataframe(df_new)

if "page" not in st.session_state:
    st.session_state.page = "Dataset"
if st.sidebar.button("Dataset"):
    st.session_state.page = "Dataset"

if st.sidebar.button("🏠 Home"):
    st.session_state.page = "home"
if st.sidebar.button("🗺️ Map"):
    st.session_state.page = "map"


#st.title("Airbnb app")
#st.header("Section 1: Price Analysis")
#st.subheader("Price distribution by bedrooms")

        #st.sidebar("BIVARIATE ANALYSIS")
if st.session_state.page == "Dataset":
    st.title("Airbnb Dataset")
    st.dataframe(df_new)
    total_missing_value=df_new.isnull().sum().sum()
    if total_missing_value==0:
        st.success("no missing value")
    else:
        st.warning(f"there is {total_missing_value} missing value in the data set")



if st.session_state.page == "home":
    st.title("Airbnb Analysis")
    analysis_type=st.sidebar.selectbox("Choose Analysis Type",["AVAILABILITY ANALYSIS",
                        "PRICE ANALYSIS","TOP TEN ANALYSIS"])
    if analysis_type=="AVAILABILITY ANALYSIS":
        #import matplotlib.pyplot as plt
        fig, ax = plt.subplots()
        avg_availability_country=df_new.groupby("country")["availability_365"].mean().sort_values()
        #avg_availability_country
        avg_availability_country.plot(kind="bar",ax=ax)
        ax.set_xlabel("country")
        ax.set_ylabel("avg_availability")
        plt.title("Average Availbility by country")
        st.pyplot(fig)
        fig, ax1 = plt.subplots()
        avg_availability=df_new.groupby("Room_type")["availability_365"].mean().sort_values().reset_index()
        #avg_availability
        sns.barplot(x="Room_type",y="availability_365",data=avg_availability,ax=ax1)
        plt.title("Average Availability per Room Type", fontsize=14, weight="bold")
        st.pyplot(fig)
    elif analysis_type=="PRICE ANALYSIS":
        #country
        fig, ax2 = plt.subplots()
        avg_price=df_new.groupby("country")["price"].mean().reset_index()
        sns.barplot(x="country",y="price",data=avg_price,ax=ax2)
        plt.xticks(rotation=45)
        plt.title("Average price by countrirs")
        st.pyplot(fig)
        #suburb avg price
        fig, ax2 = plt.subplots()
        avg_suburb=df_new.groupby("suburb")["price"].mean().sort_values(ascending=False).head(10).reset_index()
        #avg_suburb
        sns.barplot(x="suburb",y="price",data=avg_suburb,ax=ax2)
        plt.xticks(rotation=80)
        plt.title("Average Price by Suburb")
        st.pyplot(fig)
        #avg price by property type
        fig, ax3 = plt.subplots()
        avg_price_property=df_new.groupby("property_type")["price"].mean().sort_values(ascending=False).head(10).reset_index()
        sns.barplot(x="property_type",y="price",data=avg_price_property,ax=ax3)
        plt.xticks(rotation=80)
        plt.title("Average Price by Property Type")
        st.pyplot(fig)
        fig, ax4 = plt.subplots()
        pivot_tab=df_new.pivot_table(index="country",columns="Room_type",values="price",aggfunc="mean")
        sns.heatmap(pivot_tab, annot=True, fmt=".0f", cmap="YlGnBu",ax=ax4)
        plt.title("Average Price (Country vs Room Type)")
        st.pyplot(fig)
        # average price by top ten property type based oncountry wise
        fig, ax5 = plt.subplots()
        pivot_tab=df_new.pivot_table(index="country",columns="property_type",values="price",aggfunc="mean")
        top_ten=df_new["property_type"].value_counts().head(10).index
        df_pro=df_new[df_new["property_type"].isin(top_ten)]
        pivot_tab_pro=df_pro.pivot_table(index="country",columns="property_type",values=("price"),aggfunc="mean")
        sns.heatmap(pivot_tab_pro, annot=True, fmt=".0f", cmap="YlGnBu",ax=ax5)
        plt.title("Average Price for Top Ten Property_Type Based on Country wise ")
        st.pyplot(fig)
    elif analysis_type=="TOP TEN ANALYSIS":
        fig, ax6 = plt.subplots()
        top_ten=df_new.groupby(["suburb","country"])["price"].mean().sort_values(ascending=False).head(10).reset_index()
        #top_ten
        sns.barplot(x="suburb",y="price",hue="country",data=top_ten,ax=ax6)
        plt.xticks(rotation=80)
        plt.title("TOP TEN SUBURB")
        st.pyplot(fig)
        fig, ax7 = plt.subplots()
        top_ten_host=df_new["host_id"].value_counts().head(10).index
        top_ten_df_host=df_new[df_new["host_id"].isin (top_ten_host) ]
        avg_price_top_host=top_ten_df_host.groupby("host_id")["price"].mean()
        #avg_price_top_host
        avg_price_top_host.sort_values(ascending=False).plot(kind="bar", color="blue",ax=ax7)  # peach color
        plt.title('Average Price of Top 10 Hosts')
        plt.xlabel('Host ID')
        plt.ylabel('Average Price')
        st.pyplot(fig)
        #listing based  top 10 host 
        #Top Ten HOST
        import matplotlib.pyplot as plt

# Top 10 hosts with most listings
        fig, ax9 = plt.subplots()
        top_ten_host = df_new["host_id"].value_counts().head(10)

        # Plot
        #plt.figure(figsize=(10,6))
        top_ten_host.plot(kind="bar", color="skyblue",ax=ax9)
        plt.xlabel("Host ID")
        plt.ylabel("Number of Listings")
        plt.title("Top 10 Hosts by Number of Listings")
        plt.xticks(rotation=80)
        st.pyplot(fig)


        fig, ax8 = plt.subplots(figsize=(8,4))
        sns.countplot(x="Room_type", hue="cancellation_policy", data=df_new, ax=ax8)
        plt.title("Room Type vs Cancellation Policy")
        st.pyplot(fig)
    #map
elif st.session_state.page == "map":
        if "map_shown" not in st.session_state:
            st.session_state.map_shown = False
        show_map=st.sidebar.button("Show Map")


        if show_map:
            st.session_state.map_shown = True

        if st.session_state.map_shown:
            st.subheader("Map Visualization")
            center_lat = df_new["latitude"].mean()
            center_lon = df_new["longitude"].mean()

            # Base map
            m = folium.Map(location=[center_lat, center_lon], zoom_start=10)


            # ஒவ்வொரு Airbnb listing-க்கும் marker இடுறது
            for i, row in df_new.iterrows():
                folium.CircleMarker(
                    location=[row["latitude"], row["longitude"]],
                    radius=2,   # marker size
                    tooltip=f"Price: {row['price']}",  # click பண்ணும்போது show ஆகும்
                    color="blue",
                    fill=True,
                    fill_color="blue"
                ).add_to(m)
            st_folium(m, width=700, height=500)
        else:
            st.error("No valid coordinates found to plot map")







        


        
    #lif analysis_type == "MULTIVARIATE ANALYSIS":
            
    











