import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from model import simulate, COMPONENTS, DEFAULT

st.set_page_config(page_title='DiaEquity AI',page_icon='🩺',layout='wide')
ROOT=Path(__file__).parent/'data'
@st.cache_data
def load():
    return pd.read_csv(ROOT/'illinois_health_data.csv',dtype={'LocationID':str}),json.loads((ROOT/'illinois_counties.json').read_text())
d,geo=load()
st.title('DiaEquity AI')
st.caption('Diabetes care equity & resource allocation | Illinois • 102 counties')
st.sidebar.title('Explore the platform')
page=st.sidebar.radio('Navigation',['Overview','Disease Burden','Care Gap Analysis','Budget Simulator','Model Evaluation','Methodology'])
def map_view(data,col,title,scale='YlOrRd'):
    fig=px.choropleth(data,geojson=geo,locations='LocationID',color=col,hover_name='LocationName',color_continuous_scale=scale,title=title)
    fig.update_geos(fitbounds='locations',visible=False);fig.update_layout(height=550,margin=dict(l=0,r=0,t=50,b=0));st.plotly_chart(fig,use_container_width=True)
def download(data,name):
    st.download_button('Download CSV',data.to_csv(index=False),name,'text/csv')
if page=='Overview':
    a,b,c,e=st.columns(4);a.metric('Counties',len(d));b.metric('Estimated adults with diabetes',f'{d.Estimated_Diabetes_Cases.sum():,.0f}');c.metric('Primary care MDs',f'{d.Primary_Care_MD.sum():,.0f}');e.metric('Counties with zero recorded MDs',int(d.Primary_Care_MD.eq(0).sum()))
    st.markdown('Explore geographic disease burden, workforce gaps and hypothetical funding policies using public county-level data.')
    map_view(d,'Care_Gap_Index','Default care gap priority index')
    st.info('Research prototype — not clinical advice or an official funding recommendation.')
elif page=='Disease Burden':
    col=st.radio('Measure',['DIABETES_adjusted','DIABETES_crude','Estimated_Diabetes_Cases'],format_func=lambda x:{'DIABETES_adjusted':'Age-adjusted prevalence (%)','DIABETES_crude':'Crude prevalence (%)','Estimated_Diabetes_Cases':'Estimated adults with diagnosed diabetes'}[x])
    map_view(d,col,'Diabetes burden');st.dataframe(d[['LocationName',col]].sort_values(col,ascending=False),hide_index=True)
    st.caption('Estimated cases = adult population × crude prevalence; not observed patient counts.')
elif page=='Care Gap Analysis':
    map_view(d,'Care_Gap_Index','Relative care gap priority')
    top=d.nlargest(10,'Care_Gap_Index').copy(); labels=['Disease burden','Supply gap','Social vulnerability','Health risk']
    for col,label,w in zip(COMPONENTS,labels,DEFAULT): top[label]=top[col]*w/100
    st.plotly_chart(px.bar(top,x=labels,y='LocationName',orientation='h',title='Top ten priority counties: weighted drivers').update_layout(yaxis={'categoryorder':'total ascending'}),use_container_width=True)
    download(d,'care_gap.csv')
elif page=='Budget Simulator':
    st.subheader('Interactive policy simulation')
    a,b=st.columns(2);budget=a.number_input('Total budget ($)',min_value=10000,value=1000000,step=50000);minimum=b.number_input('Minimum per county ($)',min_value=0,value=2000,step=500)
    share=a.slider('Minimum high-priority funding (%)',0,100,40)/100;cap=b.slider('Maximum per county (%)',1,100,15)/100
    st.markdown('**Policy weights** (automatically normalized to sum to 100%)')
    weights=[c.slider(label,0,100,w,key=label) for c,label,w in zip(st.columns(4),['Disease burden','Supply gap','Social vulnerability','Health risk'],DEFAULT)]
    try:
        out,ev=simulate(d,budget,minimum,share,cap,weights)
    except ValueError as exc: st.warning(str(exc));st.stop()
    st.dataframe(ev.round(3),hide_index=True);map_view(out,'DiaEquity Optimization','Optimized funding ($)','Blues')
    st.dataframe(out[['LocationName','Priority_Rank','DiaEquity Optimization','Equal Allocation','Population-Based','Care Gap-Based']].sort_values('DiaEquity Optimization',ascending=False),hide_index=True);download(out,'simulated_allocation.csv')
    st.caption('The objective is a weighted proxy, not predicted health improvement. Funding can concentrate in a few counties.')
elif page=='Model Evaluation':
    ev=pd.read_csv(ROOT/'model_evaluation.csv');st.dataframe(ev.round(3),hide_index=True)
    metrics=['High-Priority Funding (%)','Weighted Benefit Score','Zero-MD County Funding (%)'];st.plotly_chart(px.bar(ev.melt(id_vars='Strategy',value_vars=metrics),x='variable',y='value',color='Strategy',barmode='group',labels={'variable':'Metric','value':'Value'}),use_container_width=True)
    st.subheader('Policy sensitivity');st.dataframe(pd.read_csv(ROOT/'ranking_stability.csv').round(3),hide_index=True)
    st.subheader('Budget sensitivity');st.dataframe(pd.read_csv(ROOT/'budget_sensitivity.csv').round(3),hide_index=True)
    st.warning('Internal scenario comparison only. Baselines are unconstrained; the optimized strategy is constrained. No held-out clinical validation.')
else:
    st.markdown('''### Data and methods
- CDC PLACES County Data, 2025 release: 2023 estimates. [CDC PLACES](https://www.cdc.gov/places/)
- HRSA Area Health Resources Files: 2023 primary care MD counts and rates. [HRSA AHRF](https://data.hrsa.gov/topics/health-workforce/ahrf)
- County boundaries: [Plotly county GeoJSON](https://github.com/plotly/datasets/blob/master/geojson-counties-fips.json).

The care gap index combines min–max normalized disease burden (30%), workforce shortage (30%), social vulnerability (25%) and health risk (15%). The linear program maximizes funding weighted by a proxy combining normalized estimated cases (40%) and the care gap index (60%), subject to budget, minimum, cap and priority-share constraints.

### Limitations
County-level ecological estimates cannot identify individual risk or unmet need. MD counts exclude other clinician types and cross-county access. Weights and funding constraints are hypothetical. The model is not trained machine learning and has no external clinical validation. Gini measures concentration across counties, not equity per patient. No actual cost savings or health outcomes are estimated. Potential harms include underfunding counties with unmeasured needs and reinforcing incomplete workforce data. Human review is required.''')
st.sidebar.caption('Research prototype • Public aggregate data only')
