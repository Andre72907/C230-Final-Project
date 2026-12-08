'''
Name: Andre Gagner
Assignment: Final
LLM: Copilot
Date: 12/9/26
'''

import streamlit as st
import pydeck as pdk
import pandas as pd
import os
import pprint as pp
import matplotlib.pyplot as plt

def getData():
    #[LIST_OF_DICTS] 
    # Here AI helped me with the below variable.
    # It was intitally not working and kept bouncing back 
    # errors as it could not properly find my csv.
    DIRNAME = r"C:\Users\gagne\OneDrive - Bentley University\CS230\Final Project"
    EXT = ".csv"
    date_dict = {}
    for file_f in os.scandir(DIRNAME):
        if file_f.path.endswith(EXT):
            with open(file_f.path,"r") as myfile:
                myfile.readline() # skip the header line
                for line in myfile:
                    dateTime, lat, lon, base = line.strip("\n").split(",")
                    #[STR_CLEAN]
                    # AI gave me the above line
                    # This did partially what I needed it to do but 
                    # I needed more. I ended up adding the below line
                    # this gave me more freedom in how I was able to iterate through
                    # This dictionary as well as future dataframe
                    date, time = dateTime.split(" ")
                    #[List_Comp] 
                    # AI gave me this first part. It make sure that when a
                    # new date is encountered it creates a new area for it go into
                    # What I add makes it into a dictionary of dictionary 
                    # This creates a more orginized and overall better work
                    if date not in date_dict:
                        date_dict[date] = {}
                    if time not in date_dict[date]:
                        date_dict[date][time] = []
                    date_dict[date][time].append([lat, lon, base])
    return date_dict

def display_map(dates ,date_dict):
    locations = []
    for date in date_dict:
        if date in dates:
            for time in date_dict[date]:
                for pickup in date_dict[date][time]:
                    lat, lon, base = pickup
                    locations.append({"lat": float(lat), "lon": float(lon), "base": base})
    
    if len(locations) != 0:
        df = pd.DataFrame(locations)
        view_state = pdk.ViewState(
        latitude=df["lat"].mean(),
        longitude=df["lon"].mean(),
        zoom = 10,
        pitch = 20)
        layer1 = pdk.Layer('ScatterplotLayer',
        data = df,
        get_position = '[lon, lat]',
        get_radius = 100,
        get_color = [255,20,147],
        pickable = True)
        tool_tip = {"html": "Base:<br/> <b>{base}</b> ",
            "style": { "backgroundColor": "white",
                        "color": "black"}}
        map = pdk.Deck(map_style= None,    
            initial_view_state=view_state,
            layers=[layer1],
            tooltip = tool_tip) 
        st.pydeck_chart(map)

def bar_chart(date_dict):
    st.sidebar.header('Inputs')
    categories = ["Base", "Date","Hours"]
    selection = st.sidebar.radio("Please select a category to view: ", categories)
    df = pd.DataFrame(date_dict)
    st.header(f"Number of Pick Ups by {selection}")
    if selection == "Date":
        dateCount = []
        dates = []
        for date in date_dict:
            dates.append(date)
            count = 0
            for time in date_dict[date]:
                count += len(date_dict[date][time])
            dateCount.append(count)
        plt.xticks(rotation = 270)
        plt.bar(dates, dateCount, color = "SkyBlue")
        st.pyplot(plt)
    if selection == "Hours":
        x = range(24)
        values = [0] * 24
        for time, row in df.iterrows():
            hour = int(time.split(":")[0])
            for data in row:
                #[INPUT_CHECK] IDENTIFY & EXPLAIN
                # This part of the code was given me by AI to 
                # handle the errors that occured when the
                # for loop was given a NaN value
                if isinstance(data, list):
                    values[hour] += len(data)
        plt.xticks(rotation = 270)
        plt.bar(x, values, color = "SkyBlue")
        st.pyplot(plt)
    if selection == "Base":
        bases = {}
        for i, row in df.iterrows():
            for data in row:
                if isinstance(data, list):
                    #[DICT_DRIVEN] 
                    # Previously this was not working 
                    # this was due to data[2] being out of range
                    # adding the extra for loop fixed this issue 
                    # and properly counted the bases 
                    for pickup in data:
                        base = pickup[2]
                        if base not in bases:
                            bases[base] = 1
                        else:
                            bases[base] += 1
        plt.xticks(rotation = 270)
        plt.bar(bases.keys(), bases.values(), color = "SkyBlue")
        st.pyplot(plt)

def betweenTimes(date_dict ,startTime = 0 , endTime = 24):

    #[AI REWRITE]
    #AI CODE 
    #timeCounter = 0
    #for date in date_dict:
        #for time in date_dict[date]:
        #if startTime <= time <= endTime:
                        #timeCounter += 1
    #Mine is better because it
    #taken into account that time is
    #stored as a string including a
    #":" as well as the fact that within a single date mutiple pickups can occur at the same time
    if startTime <= endTime:
        timeCounter = 0
        for date in date_dict:
            for time in date_dict[date]:
                if startTime <= int(time.replace(":","")) <= endTime:
                    timeCounter += len(date_dict[date][time])
        st.write(f"There are {timeCounter} pick ups ")
    else:
        st.write("Start time less than end time!")


def WeekdayPop(date_dict):
    #What was the most common base on a particular day of the week
    #4/1/14 was a tuesday
    place =  st.selectbox('Select how common of a base:' , ('Most', 'Second', 'Third', 'Fourth', 'Least'))
    place_index = {'Most': -1, 'Second' : 3, 'Third': 2, 'Fourth': 1, 'Least' : 0}
    weekday = st.selectbox(
        'Select day of the week: ',
        ('Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'))
    weekday_index = {'Monday' : 6, 'Tuesday': 0, 'Wednesday' : 1, 'Thursday': 2, 'Friday' : 3, 'Saturday': 4 , 'Sunday': 5}
    count = weekday_index[weekday]
    bases = {}
    for date in date_dict.keys():
        if count == 0 or count%7 == 0:
            for time in date_dict[date]:
             for data in date_dict[date][time]:
                    base = data[2]
                    if base not in bases:
                        bases[base] = 1
                    else:
                        bases[base] += 1
        count += 1
    sortedlist = sorted(bases.items(), key=lambda item: item[1])
    CommonBase = sortedlist[place_index[place]][0]
    CommonBaseCount = sortedlist[place_index[place]][1]
    st.write(f"The {place} common base on {weekday}s is {CommonBase} with {CommonBaseCount} pickups!")
    
def EvenOdd(date_dict):
    #Check for number of picks up on (Even/Odd) days and at (Even/Odd) Times
    Days = st.selectbox('Select Odd or Even Days', ('Even', 'Odd'))
    Times = st.selectbox('Select Odd or Even Times', ('Even', 'Odd'))
    Count = 0
    if Days == "Odd":
        DayCount = 2
    else:
        DayCount = 1
    for date in date_dict.keys():
        if DayCount%2 == 0:
            for time in date_dict[date]:
                hour = int(time.split(":")[0])
                if Times == "Even":
                    if hour%2 == 0 or hour == 0:
                        Count += 1
                else:
                    if hour%2 != 0 and hour != 0:
                        Count += 1
        DayCount += 1
    st.write(f"The number of Pickups on {Days} days at {Times} times is {Count}!")


def main():
    st.title("Uber Pickup Information in New York City")
    date_dict = getData()
    st.write("Map of Pickups by Date")
    dates = st.multiselect("Dates:", list(date_dict.keys()))
    display_map(dates ,date_dict)
    st.write("Find Number of Pickups in between two times:")
    starttime = st.number_input("Enter start time: ",0, 2400,0)
    endtime = st.number_input("Enter start time: ",0, 2400, 2400)
    betweenTimes(date_dict, starttime, endtime)
    st.write("Pickups based on day of the week and base")
    WeekdayPop(date_dict)
    st.write("Pickups on Even versus Odd Days and Times")
    EvenOdd(date_dict)
    bar_chart(date_dict)





main()