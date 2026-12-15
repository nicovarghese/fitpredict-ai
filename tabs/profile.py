from datetime import date
import pandas as pd
import streamlit as st
from ui.components import section_header,empty_state
from calculations import ACTIVITY,goal_estimate
from database import connect,get_profile,save_profile,record_weight

def render():
    """Render the Profile and Goals editor with live estimates and weight history."""
    section_header('👤 Profile & Goals','Set your details and see estimates based on your activity and goal.')
    old=get_profile() or (170,70,20,'Male','Moderate','Gain muscle',75)
    left,right=st.columns([1.05,1],gap='large')
    with left:
        with st.form('profile_form'):
            st.markdown('#### Your details')
            a,b=st.columns(2)
            h=a.number_input('Height (cm)',100.,250.,float(old[0]),step=1.)
            w=b.number_input('Current weight (kg)',20.,350.,float(old[1]),step=.1,format='%.1f')
            age=a.number_input('Age',13,100,int(old[2]),step=1)
            genders=['Male','Female']; gender=st.selectbox('Gender',genders,index=genders.index(old[3]) if old[3] in genders else 0)
            activities=list(ACTIVITY); activity=st.selectbox('Activity level',activities,index=activities.index(old[4]) if old[4] in activities else 2,help='Sedentary: little exercise · Light: 1–3 days/week · Moderate: 3–5 · Active: 6–7')
            goals=['Gain muscle','Lose fat','Maintain']; goal=st.selectbox('Goal',goals,index=goals.index(old[5]) if old[5] in goals else 0)
            target=st.number_input('Target weight (kg)',20.,350.,float(old[6]),step=.1,format='%.1f')
            submitted=st.form_submit_button('Save profile and goal',type='primary',use_container_width=True)
        if submitted:
            save_profile((h,w,age,gender,activity,goal,target)); record_weight(date.today().isoformat(),w)
            st.toast('Profile saved successfully.',icon='✅'); st.rerun()
        if (goal=='Gain muscle' and target<w) or (goal=='Lose fat' and target>w):
            st.warning('Your target weight may conflict with the selected goal. Review the goal and target.')
    with right:
        st.markdown('#### Your estimate')
        bmr,tdee,daily,weeks,advice=goal_estimate(h,w,age,gender,activity,goal,target)
        bmi=w/((h/100)**2); category='Underweight' if bmi<18.5 else 'Healthy range' if bmi<25 else 'Overweight' if bmi<30 else 'Obesity range'
        c1,c2=st.columns(2); c1.metric('BMI',f'{bmi:.1f}',category); c2.metric('BMR',f'{bmr:.0f} kcal/day')
        c3,c4=st.columns(2); c3.metric('Maintenance calories (TDEE)',f'{tdee:.0f} kcal/day'); c4.metric('Daily calorie target',f'{daily:.0f} kcal/day')
        c5,c6=st.columns(2); c5.metric('Estimated time to target',f'{weeks:.1f} weeks' if weeks is not None else 'Not estimated'); c6.metric('Expected weekly change',f'{abs(target-w)/weeks:.2f} kg/week' if weeks else '—')
        st.caption(advice)
        with st.expander('Estimate at target weight'):
            tbmr,ttdee,tcals,_,_=goal_estimate(h,target,age,gender,activity,goal,target)
            st.write(f'At {target:.1f} kg, estimated maintenance is **{ttdee:.0f} kcal/day** and goal intake is **{tcals:.0f} kcal/day**. This is a future estimate, not a target to jump to now.')
    st.divider(); section_header("⚖️ Today's weight",'Log your weight for today and review recent entries.')
    with st.form('weight_form'):
        wt=st.number_input('Weight (kg)',20.,350.,float(w),step=.1,format='%.1f',key='today_weight')
        log=st.form_submit_button("Log today's weight",type='primary')
    if log:
        record_weight(date.today().isoformat(),wt); st.toast('Weight logged.',icon='✅'); st.rerun()
    with connect() as con: rows=con.execute('SELECT date,weight FROM weight_log WHERE is_demo=0 ORDER BY date DESC LIMIT 10').fetchall()
    if rows: st.dataframe(pd.DataFrame(rows,columns=['Date','Weight (kg)']),hide_index=True,use_container_width=True)
    else: empty_state('No weight history yet','Log your first weight to start tracking progress.')
    st.caption('Estimates are simplified and are not medical advice. If you are under 18 or planning a large weight change, involve a parent/guardian and qualified clinician.')
