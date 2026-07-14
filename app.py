import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="EduPro Instructor & Course Analytics", layout="wide")

@st.cache_data
def load_data():
    xl = pd.ExcelFile("EduPro_Online_Platform.xlsx")
    teachers = xl.parse("Teachers")
    courses = xl.parse("Courses")
    transactions = xl.parse("Transactions")
    master = transactions.merge(courses, on="CourseID", how="left").merge(teachers, on="TeacherID", how="left")
    return teachers, courses, master

teachers, courses, master = load_data()

st.title("EduPro: Instructor & Course Quality Analytics")

st.sidebar.header("Filters")
expertise_filter = st.sidebar.multiselect("Instructor Expertise", teachers["Expertise"].unique(), default=list(teachers["Expertise"].unique()))
category_filter = st.sidebar.multiselect("Course Category", courses["CourseCategory"].unique(), default=list(courses["CourseCategory"].unique()))
level_filter = st.sidebar.multiselect("Course Level", courses["CourseLevel"].unique(), default=list(courses["CourseLevel"].unique()))
rating_range = st.sidebar.slider("Teacher Rating Range", 1.0, 5.0, (1.0, 5.0), 0.1)

f_teachers = teachers[(teachers["Expertise"].isin(expertise_filter)) & (teachers["TeacherRating"].between(*rating_range))]
f_master = master[(master["Expertise"].isin(expertise_filter)) & (master["CourseCategory"].isin(category_filter)) & (master["CourseLevel"].isin(level_filter))]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Avg Teacher Rating", round(f_teachers["TeacherRating"].mean(), 2))
c2.metric("Avg Course Rating", round(f_master["CourseRating"].mean(), 2))
c3.metric("Instructors", f_teachers.shape[0])
c4.metric("Transactions", f_master.shape[0])

st.subheader("Instructor Performance Leaderboard")
st.dataframe(f_teachers.sort_values("TeacherRating", ascending=False)[["TeacherName","Expertise","YearsOfExperience","TeacherRating"]], use_container_width=True)

st.subheader("Experience vs Rating")
fig1 = px.scatter(f_teachers, x="YearsOfExperience", y="TeacherRating", color="Expertise", trendline="ols")
st.plotly_chart(fig1, use_container_width=True)

st.subheader("Course Quality Heatmap")
pivot = f_master.pivot_table(values="CourseRating", index="CourseCategory", columns="CourseLevel", aggfunc="mean")
fig2 = px.imshow(pivot, text_auto=".2f", color_continuous_scale="Blues", aspect="auto")
st.plotly_chart(fig2, use_container_width=True)

st.subheader("Expertise-wise Performance")
exp_perf = f_teachers.groupby("Expertise")["TeacherRating"].mean().sort_values(ascending=False).reset_index()
fig3 = px.bar(exp_perf, x="Expertise", y="TeacherRating", color="TeacherRating")
st.plotly_chart(fig3, use_container_width=True)