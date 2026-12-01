import pandas as pd
import streamlit as st
from db import Database
from service import FoodSafetyService

st.set_page_config(page_title='FoodSafeDB',page_icon='🍽️',layout='wide')
st.title('FoodSafeDB')
st.caption('NYC food inspection explorer • Independent educational project • Follow-ups are local notes, not official enforcement records.')
db=Database(); svc=FoodSafetyService(db)
page=st.sidebar.radio('Navigation',['Overview','Restaurant explorer','Local follow-ups'])

def df(rows): return pd.DataFrame(rows)

def chart(sql,label):
    data=df(db.query(sql))
    if not data.empty:
        for column in data.columns:
            if column != label:
                data[column] = pd.to_numeric(data[column])
        st.bar_chart(data.set_index(label))
    else: st.info('No data available.')

try:
    if page=='Overview':
        counts=db.query('SELECT (SELECT COUNT(*) FROM restaurants) AS restaurants,(SELECT COUNT(*) FROM inspections) AS inspections,(SELECT COALESCE(SUM(source_row_count),0) FROM inspection_violations) AS citation_rows,(SELECT COUNT(*) FROM follow_ups WHERE status<>\'Closed\') AS active_followups')[0]
        for col,(k,v) in zip(st.columns(4),counts.items()): col.metric(k.replace('_',' ').title(),v)
        left,right=st.columns(2)
        with left:
            st.subheader('Inspection grades'); chart("SELECT COALESCE(NULLIF(grade,''),'Ungraded') AS grade,COUNT(*) AS inspections FROM inspections GROUP BY COALESCE(NULLIF(grade,''),'Ungraded')",'grade')
        with right:
            st.subheader('Most frequent violation codes'); chart('SELECT v.code,SUM(iv.source_row_count) AS citations FROM inspection_violations iv JOIN violations v USING(violation_id) GROUP BY v.code ORDER BY citations DESC LIMIT 10','code')
        st.subheader('Restaurants by borough'); chart("SELECT COALESCE(borough,'Unknown') AS borough,COUNT(*) AS restaurants FROM restaurants GROUP BY COALESCE(borough,'Unknown')",'borough')
        st.caption('All counts describe the imported sample, not the entire city. Inspection grades are historical, not necessarily current.')
    elif page=='Restaurant explorer':
        boroughs=['']+[r['borough'] for r in db.query('SELECT DISTINCT borough FROM restaurants WHERE borough IS NOT NULL AND borough<>\'\' ORDER BY borough')]
        grades=['']+[r['grade'] for r in db.query('SELECT DISTINCT grade FROM inspections WHERE grade IS NOT NULL AND grade<>\'\' ORDER BY grade')]
        a,b,c=st.columns(3); text=a.text_input('Restaurant name or CAMIS'); borough=b.selectbox('Borough',boroughs); grade=c.selectbox('Historical grade',grades)
        rows=svc.search(text,borough,grade); st.dataframe(df(rows),hide_index=True); st.caption('Up to 500 matching restaurants.')
        if rows:
            labels={r['camis']:f"{r['name'] or 'Unnamed'} · {r['camis']}" for r in rows}
            selected=st.selectbox('Inspection history',list(labels),format_func=labels.get)
            st.dataframe(df(svc.history(selected)),hide_index=True); st.subheader('Violation history'); st.dataframe(df(svc.citations(selected)),hide_index=True)
    else:
        st.warning('These records are created by you and are not NYC DOHMH compliance actions.')
        mode=st.radio('Action',['Create','Edit / delete'],horizontal=True)
        statuses=['Open','In progress','Closed']
        if mode=='Create':
            restaurants=svc.search(st.text_input('Find a restaurant by name or CAMIS'))
            if restaurants:
                names={r['camis']:f"{r['name']} · {r['camis']}" for r in restaurants}
                rid=st.selectbox('Restaurant',list(names),format_func=names.get)
                history=svc.history(rid); opts={r['inspection_id']:f"{r['inspection_date']} · {r['inspection_type']} · {r['inspection_id'][:8]}" for r in history}
                if opts:
                    with st.form('create'):
                        iid=st.selectbox('Inspection',list(opts),format_func=opts.get); notes=st.text_area('Notes',max_chars=1000); due=st.date_input('Due date'); status=st.selectbox('Status',statuses)
                        if st.form_submit_button('Create local follow-up'): svc.create(iid,notes,due,status); st.success('Created.')
                else: st.info('No inspection available for this restaurant.')
        else:
            rows=svc.followups(); opts={r['follow_up_id']:r for r in rows}
            if opts:
                fid=st.selectbox('Follow-up',list(opts),format_func=lambda x:f"#{x} · {opts[x]['name']}"); item=opts[fid]
                with st.form(f'edit{fid}'):
                    notes=st.text_area('Notes',item['notes'],max_chars=1000); due=st.date_input('Due date',item['due_date']); status=st.selectbox('Status',statuses,index=statuses.index(item['status']))
                    if st.form_submit_button('Save changes'): svc.update(fid,notes,due,status); st.success('Saved.')
                if st.checkbox('Confirm deletion',key=f'confirm{fid}') and st.button('Delete local follow-up'): svc.delete(fid); st.rerun()
            else: st.info('No local follow-ups yet.')
        st.subheader('All local follow-ups'); st.dataframe(df(svc.followups()),hide_index=True)
except ValueError as exc:
    st.error(str(exc))
except Exception:
    st.error('Unable to complete the database operation. Check database setup and permissions, then retry.')
