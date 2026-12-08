"""Local buildathon administration page; not an authenticated admin service."""
import inspect
import pandas as pd
import streamlit as st
from frontend import api_client as api
from frontend.config import CUSTOMER_IDS
from frontend.components.ui_components import render_page_header

TICKET_NEXT = {'Open':['In Progress','Closed'], 'In Progress':['Awaiting Customer','Resolved'], 'Awaiting Customer':['In Progress','Resolved'], 'Resolved':['Closed','In Progress']}
RETURN_NEXT = {'Requested':['Under Review','Rejected'], 'Under Review':['Approved','Rejected'], 'Approved':['Pickup Scheduled'], 'Pickup Scheduled':['Product Received'], 'Product Received':['Refunded','Replaced']}

@st.cache_data(ttl=20, show_spinner=False)
def load_records():
    data = {k:[] for k in ('orders','tickets','returns')}
    errors = []
    for cid in CUSTOMER_IDS:
        for key, fetch in [('orders',api.get_orders),('tickets',api.get_tickets),('returns',api.get_returns)]:
            try:
                result = fetch(cid)
                if result.get('success') is True and isinstance(result.get(key),list):
                    for record in result[key]:
                        if isinstance(record,dict) and record.get('customer_id',cid)==cid:
                            data[key].append(dict(record,customer_id=cid))
                elif 'no matching' not in str(result.get('message','')).lower():
                    errors.append(f'{cid}: {key} unavailable')
            except Exception:
                errors.append(f'{cid}: {key} unavailable')
    return data, errors

def update_record(kind, row, status, remarks):
    # Reuse backend validation and file locking, never edit Excel directly.
    if kind=='tickets':
        from tools.ticket_tools import update_ticket_status as update
        ident='ticket_id'
    else:
        from tools.return_tools import update_return_status as update
        ident='return_id'
    params=inspect.signature(update).parameters
    values={ident:row[ident], 'customer_id':row['customer_id'], 'status':status,'new_status':status,'remarks':remarks,'admin_remarks':remarks,'resolution':remarks,'resolution_notes':remarks,'notes':remarks}
    kwargs={k:values[k] for k in params if k in values}
    if ident not in kwargs or not ({'status','new_status'} & kwargs.keys()):
        raise RuntimeError('Backend update signature is not supported.')
    inspect.signature(update).bind(**kwargs)
    return update(**kwargs)

def management(kind, rows, transitions):
    if not rows:
        st.info('No records available.')
        return
    ident='ticket_id' if kind=='tickets' else 'return_id'
    st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True)
    eligible=[r for r in rows if r.get(ident) and transitions.get(r.get('status'))]
    if not eligible:
        st.info('No records eligible for a status update.')
        return
    selected=st.selectbox('Select record',eligible,format_func=lambda r:f"{r[ident]} | {r['customer_id']} | {r.get('status')}",key=f'admin_{kind}_record')
    options=transitions[selected['status']][:]
    if kind=='returns' and selected['status']=='Product Received':
        options=['Replaced'] if selected.get('request_type')=='Replacement' else ['Refunded']
    with st.form(f'admin_{kind}_update'):
        status=st.selectbox('New status',options)
        remarks=st.text_area('Admin remarks')
        submit=st.form_submit_button('Update status')
    if submit:
        if not remarks.strip():
            st.warning('Enter admin remarks before updating.')
            return
        try:
            result=update_record(kind,selected,status,remarks.strip())
            if isinstance(result,dict) and result.get('success') is True:
                load_records.clear()
                st.success('Status updated. Refresh to view the latest records.')
            else:
                st.error(str(result.get('message','Update rejected')) if isinstance(result,dict) else 'Update could not be confirmed.')
        except Exception as exc:
            st.error(f'Update unavailable: {type(exc).__name__}: {exc}')

def render_admin(customer_id='',customer_name=''):
    render_page_header(title='Admin Dashboard',subtitle='Manage demo customer support operations.',icon='⚙️')
    st.warning('Local demonstration only. No administrator authentication or role-based access. Do not expose publicly. Status updates do not transfer money.')
    if st.button('Refresh records',key='admin_refresh'):
        load_records.clear()
    with st.spinner('Loading customer records...'):
        data,errors=load_records()
    if errors:
        st.warning('Some datasets could not be loaded; totals may be incomplete.')
        with st.expander('Data availability details'):
            st.write(errors)
    cols=st.columns(4)
    cols[0].metric('Demo customer IDs',len(CUSTOMER_IDS))
    cols[1].metric('Orders loaded',len(data['orders']))
    cols[2].metric('Open tickets loaded',sum(r.get('status') not in ('Resolved','Closed') for r in data['tickets']))
    cols[3].metric('Returns loaded',len(data['returns']))
    overview,tickets,returns=st.tabs(['Overview','Support tickets','Returns & refunds'])
    with overview:
        for key in ('orders','tickets','returns'):
            st.subheader(key.title()+' by status')
            if data[key]:
                df=pd.DataFrame(data[key])
                fields = ('order_status', 'status') if key == 'orders' else ('status',)
                field = next((name for name in fields if name in df.columns), None)
                if field is not None:
                    st.bar_chart(df[field].fillna('Unknown').value_counts())
                else:
                    st.info('Status field unavailable.')
            else: st.info('No records loaded.')
    with tickets: management('tickets',data['tickets'],TICKET_NEXT)
    with returns: management('returns',data['returns'],RETURN_NEXT)
