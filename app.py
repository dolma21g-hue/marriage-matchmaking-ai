import os
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Matchmaking CEO Decision Support", page_icon="💍", layout="wide")
st.title("💍 Matchmaking CEO Decision-Support Dashboard")
st.caption("MIS PBL #2 | Evidence-led analysis of the classroom matchmaking dataset")

@st.cache_data
def load_data():
    path = "marriage_data.csv"
    data = pd.read_csv(path)
    data["Religion"] = data["Religion"].fillna("Not recorded")
    return data

df = load_data()

with st.sidebar:
    st.header("Dashboard filter")
    age_min, age_max = st.slider("Wife's age range", int(df.AgeF.min()), int(df.AgeF.max()), (int(df.AgeF.min()), int(df.AgeF.max())))
    religion_options = sorted(df.Religion.unique().tolist())
    religion_filter = st.multiselect("Religion category", religion_options, default=religion_options)
    st.caption("Filters affect dashboard metrics and charts. The agent reports full-dataset results unless stated otherwise.")

filtered = df[df.AgeF.between(age_min, age_max) & df.Religion.isin(religion_filter)]
if filtered.empty:
    st.warning("No records match the selected filters. Change the filter to see results.")
else:
    total = len(filtered)
    success_rate = filtered.Success.mean()*100
    age_eligible = filtered[(filtered.AgeM <= 39) & (filtered.AgeF <= 36)]
    eligible_rate = age_eligible.Success.mean()*100 if len(age_eligible) else float('nan')
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Couple records", f"{total:,}")
    c2.metric("Observed success rate", f"{success_rate:.1f}%")
    c3.metric("Age-eligible records", f"{len(age_eligible):,}")
    c4.metric("Success in age-eligible group", f"{eligible_rate:.1f}%" if pd.notna(eligible_rate) else "N/A")

    st.subheader("Observed success by courtship length")
    x=filtered.copy()
    x["Courtship group"] = pd.cut(x.DateMth,[-0.001,6,9,12,15,18,float('inf')],labels=["0–6","6–9","9–12","12–15","15–18","18+"])
    dating=x.groupby("Courtship group",observed=False).Success.agg(Records="count",Success_rate="mean").reset_index()
    dating["Success rate (%)"]=(dating.Success_rate*100).round(1)
    left,right=st.columns(2)
    with left:
        st.bar_chart(dating.set_index("Courtship group")["Success rate (%)"])
        st.dataframe(dating[["Courtship group","Records","Success rate (%)"]],hide_index=True,use_container_width=True)
    with right:
        st.subheader("Observed success by wife's education")
        edu=filtered.groupby("EduF").Success.agg(Records="count",Success_rate="mean").reset_index()
        edu["Success rate (%)"]=(edu.Success_rate*100).round(1)
        edu=edu.sort_values("Success_rate",ascending=False)
        st.bar_chart(edu.set_index("EduF")["Success rate (%)"])
        st.dataframe(edu[["EduF","Records","Success rate (%)"]],hide_index=True,use_container_width=True)

st.divider()
st.header("Ask the CEO data-analysis agent")
st.write("Ask about matching strategy or which member profile segments are associated with stronger observed outcomes.")
examples=["Which courtship length has the highest observed success rate?", "Which female education segment has the lowest observed success rate, and what should acquisition focus on?", "Does the age-eligible group have a higher observed success rate?"]
question=st.text_input("CEO question",placeholder="e.g., Which courtship length has the highest observed success rate?")
if st.button("Analyze question",type="primary"):
    if not question.strip():
        st.warning("Enter a question first.")
    else:
        q=question.lower()
        result=None
        if any(k in q for k in ["courtship","dating","date length","months"]):
            tmp=df.copy(); tmp["Courtship group"]=pd.cut(tmp.DateMth,[-0.001,6,9,12,15,18,float('inf')],labels=["0–6","6–9","9–12","12–15","15–18","18+"])
            g=tmp.groupby("Courtship group",observed=False).Success.agg(records="count",success_rate="mean").reset_index()
            g["success_rate_pct"]=(g.success_rate*100).round(1)
            result=("matching",g.to_dict(orient="records"),"Courtship length is associated with observed success in this dataset. This is an association, not proof that extending dating causes success.")
        elif any(k in q for k in ["education","acquisition","target","attract","segment","recruit"]):
            eligible=df[(df.AgeM<=39)&(df.AgeF<=36)]
            g=eligible.groupby("EduF").Success.agg(records="count",success_rate="mean").reset_index()
            g["success_rate_pct"]=(g.success_rate*100).round(1)
            g=g.sort_values("success_rate",ascending=False)
            result=("acquisition",g.to_dict(orient="records"),"Within the dataset's age-eligible group, female education categories have different observed success rates. Use this only as a descriptive profile insight; the file contains married couples, not applicant or marketing-channel records.")
        elif "age" in q:
            g=df.assign(age_segment=((df.AgeM<=39)&(df.AgeF<=36)).map({True:"Both within HW#1 age window",False:"At least one outside window"})).groupby("age_segment").Success.agg(records="count",success_rate="mean").reset_index()
            g["success_rate_pct"]=(g.success_rate*100).round(1)
            result=("matching",g.to_dict(orient="records"),"The age-window groups differ in observed outcomes. This may reflect how the synthetic dataset was constructed and should not be treated as a causal rule or an automatic rejection policy.")
        else:
            st.warning("This prototype currently supports questions about courtship length, age groups, and female education/acquisition profiles. Try one of the examples below.")
        if result:
            topic,records,interpretation=result
            st.subheader("Data result")
            out=pd.DataFrame(records)
            st.dataframe(out,use_container_width=True,hide_index=True)
            st.info(interpretation)
            st.caption("Method: grouped descriptive statistics calculated directly from all 4,051 source records. No values were generated or filled in.")
            # Optional AI explanation: send only the small aggregate table, never the full dataset.
            api_key=os.getenv("OPENAI_API_KEY")
            try:
                if not api_key and hasattr(st,"secrets"):
                    api_key=st.secrets.get("OPENAI_API_KEY",None)
            except Exception:
                api_key=None
            if api_key:
                try:
                    from openai import OpenAI
                    client=OpenAI(api_key=api_key)
                    prompt=("You are a cautious MIS decision-support analyst. Explain this actual grouped dataset result in plain English. "
                            "Do not invent facts. Distinguish association from causation. State limitations and one practical, fair business action.\n"
                            f"CEO question: {question}\nAggregate results: {out.to_dict(orient='records')}\nInitial interpretation: {interpretation}")
                    response=client.responses.create(model="gpt-4.1-mini",input=prompt,max_output_tokens=350)
                    st.subheader("AI explanation and recommendation")
                    st.write(response.output_text)
                except Exception as e:
                    st.warning("The dataset analysis succeeded, but the optional OpenAI explanation could not be generated. Check the API key and model access. Details: "+str(e))
            else:
                st.caption("AI explanation is not connected yet. Add OPENAI_API_KEY in Streamlit Cloud → App settings → Secrets to enable it. The data analysis above works without an API key.")

st.divider()
st.subheader("Data limitations — read before making decisions")
st.warning("The workbook notes state that this is synthetic classroom data. It contains 4,051 couple records, not all registered members, unsuccessful introductions, marketing leads, acquisition channels, customer payments, or profit. Religion is missing for 2,403 records. Success is a provided 0/1 label whose operational definition is not supplied. Results describe associations only and must not be used to automatically exclude applicants.")
st.caption("Prepared for MIS PBL #2. Data source: Marriage_Data.xlsx, Data sheet. Synthetic classroom dataset; not real-world estimates.")
