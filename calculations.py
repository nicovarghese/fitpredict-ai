ACTIVITY={'Sedentary':1.2,'Light':1.375,'Moderate':1.55,'Active':1.725}
def goal_estimate(height,weight,age,gender,activity,goal,target):
    bmr=10*weight+6.25*height-5*age+(5 if gender=='Male' else -161)
    tdee=bmr*ACTIVITY[activity]
    calories=tdee+350 if goal=='Gain muscle' else tdee-450 if goal=='Lose fat' else tdee
    difference=target-weight
    weeks=abs(difference)*7700/abs(calories-tdee)/7 if difference and calories!=tdee else None
    workout={'Gain muscle':'Progressive strength training 3–4 days/week, with recovery days.','Lose fat':'Strength training 2–4 days/week, plus cardio and regular walking.','Maintain':'A balanced routine of strength training and enjoyable cardio.'}[goal]
    return bmr,tdee,calories,weeks,workout
