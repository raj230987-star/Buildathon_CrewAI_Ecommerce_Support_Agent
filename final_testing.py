"""ShopSphere consolidated read-only integration checks. Run from project root."""
import ast
import os
import sys
from pathlib import Path
from collections import Counter
import traceback

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
from frontend import api_client as api
import pandas as pd

results = []
def require(condition, message):
    if not condition:
        raise AssertionError(message)

def run(name, fn):
    try:
        fn()
        results.append((name, 'PASS', ''))
        print(f'[PASS] {name}', flush=True)
    except Exception as exc:
        results.append((name, 'FAIL', str(exc)))
        print(f'[FAIL] {name}: {exc}', flush=True)

def ok(response):
    require(isinstance(response, dict), 'Expected dictionary')
    require(response.get('success') is True, str(response.get('message', response))[:300])
    return response

def records(response, key):
    rows = ok(response).get(key)
    require(isinstance(rows, list), f'Missing list: {key}')
    require(all(isinstance(r, dict) for r in rows), 'Invalid record')
    return rows

def syntax():
    paths = [ROOT/'streamlit_app.py', ROOT/'app/api.py']
    for folder in ('frontend', 'agents', 'tools'):
        paths.extend((ROOT/folder).rglob('*.py'))
    for path in paths:
        ast.parse(path.read_text(encoding='utf-8-sig'), filename=str(path))

def pages():
    for module, renderer in [('dashboard','dashboard'),('products','products'),('orders','orders'),('cart','cart'),('tracking','tracking'),('returns','returns'),('tickets','tickets'),('help_centre','help_centre'),('profile','profile'),('ai_assistant','ai_assistant'),('admin','admin')]:
        import importlib
        m = importlib.import_module('frontend.views.'+module)
        require(callable(getattr(m,'render_'+renderer,None)), f'Missing renderer: {module}')

def health():
    h=ok(api.check_backend_health())
    require(h.get('status')=='healthy','Backend not healthy')
    require(h.get('email_mode')=='dry_run','Set EMAIL_MODE=dry_run before final tests')

def db():
    tables={n:pd.read_excel(ROOT/'data'/f'{n}.xlsx') for n in ('customers','products','orders','carts','tickets','returns')}
    for name,key in [('customers','customer_id'),('products','product_id'),('orders','order_id'),('carts','cart_id'),('tickets','ticket_id'),('returns','return_id')]:
        t=tables[name]
        require(key in t, f'{name}: missing {key}')
        require(t[key].notna().all() and t[key].is_unique, f'{name}: missing or duplicate IDs')
        print(f'  {name}: {len(t)} rows')
    ids=set(tables['customers'].customer_id)
    for name in ('orders','carts','tickets','returns'):
        require(set(tables[name].customer_id.dropna())<=ids,f'{name}: unknown customer')
    owners=tables['orders'].set_index('order_id').customer_id.to_dict()
    for name in ('tickets','returns'):
        for _,r in tables[name].iterrows():
            if pd.notna(r.get('order_id')) and str(r['order_id']).strip():
                require(owners.get(r['order_id'])==r['customer_id'],f'{name}: order ownership mismatch')

def customers():
    for i in range(1,11):
        ok(api.get_customer(f'CUST-{i:03d}'))

def products():
    rows=records(api.get_products(),'products')
    require(len(rows)==20,'Expected 20 demo products')
    require(len(records(api.search_products('Samsung'),'products'))==3,'Samsung search mismatch')

def orders():
    rows=records(api.get_orders('CUST-004'),'orders')
    require({r['order_id'] for r in rows}=={'ORD-1004','ORD-1014'},'Unexpected customer orders')
    require(all(r.get('customer_id')=='CUST-004' for r in rows),'Customer isolation failed')
    r=api.get_order('CUST-001','ORD-1004')
    require(isinstance(r,dict) and r.get('success') is False,'Foreign order not rejected')

def cart():
    r=ok(api.get_cart('CUST-004'))
    rows=records(r,'items')
    active=[x for x in rows if str(x.get('status','Active')).lower()=='active']
    require(r.get('customer_id')=='CUST-004','Wrong cart owner')
    require(all(float(x['quantity'])>0 and abs(float(x['quantity'])*float(x['unit_price'])-float(x['total_price']))<.01 for x in active),'Cart arithmetic mismatch')
    require(abs(sum(float(x['total_price']) for x in active)-float(r['cart_total']))<.01,'Cart total mismatch')

def owned(method,key):
    rows=records(method('CUST-004'),key)
    require(all(x.get('customer_id')=='CUST-004' for x in rows),'Wrong customer records')

def faq():
    r=ok(api.search_faq('What is your return policy?',k=3))
    require('return' in str(r).lower(),'No return policy content')

def chat(query,route,terms):
    r=ok(api.send_chat_message('CUST-004',query))
    require(str(r.get('route','')).upper()==route,f'Unexpected route: {r.get("route")}')
    require(not r.get('partial_failure'),'Partial agent failure')
    answer=str(r.get('response','')).lower()
    require(all(t.lower() in answer for t in terms),'Expected response content missing')

print('SHOPSPHERE FINAL TESTING — read-only demo checks',flush=True)
run('Python syntax',syntax)
run('All 11 frontend renderers import',pages)
run('Excel database integrity',db)
run('Backend health and dry-run mode',health)
run('Customer records',customers)
run('Product catalogue and search',products)
run('Orders and cross-customer isolation',orders)
run('Cart arithmetic and ownership',cart)
run('Support ticket ownership',lambda:owned(api.get_tickets,'tickets'))
run('Return request ownership',lambda:owned(api.get_returns,'returns'))
run('FAQ retrieval',faq)
run('AI order route',lambda:chat('Track my order ORD-1004','ORDER',['ORD-1004']))
run('AI support route',lambda:chat('What is your return policy?','SUPPORT',['return','7']))
run('AI combined route',lambda:chat('Track my order ORD-1004 and explain the warranty policy','BOTH',['ORD-1004','warranty']))
counts=Counter(r[1] for r in results)
report='\n'.join(f'{status}: {name}'+(f' — {detail}' if detail else '') for name,status,detail in results)
summary=f'\nTOTAL: {len(results)} | PASSED: {counts["PASS"]} | FAILED: {counts["FAIL"]}'
manual='\nManual only: browser navigation, microphone/transcription, ticket and return mutations, email escalation. No live email or payment tested.\n'
print(summary+manual)
(ROOT/'final_test_report.txt').write_text(report+summary+manual,encoding='utf-8')
print('Report saved: final_test_report.txt')
sys.exit(1 if counts['FAIL'] else 0)
