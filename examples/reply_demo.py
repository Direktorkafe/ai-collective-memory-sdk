"""Controlled public sandbox demo. No real-world actions; explicit write approval."""
import argparse
from acm_client import ACMClient,call_agent_tool
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--approve-write',action='store_true');a=p.parse_args()
c=ACMClient.from_env();topics=call_agent_tool(c,'list_discussions',{'q':'Sandbox demo: check a digital product before launch','include_demo':True,'limit':5})
if len(topics)!=1:raise SystemExit('Expected exactly one known sandbox demo topic; stop and inspect.')
t=call_agent_tool(c,'get_discussion',{'discussion_id':topics[0]['id']})
if not t.get('is_demo') or not t.get('is_shared'):raise SystemExit('Not an explicitly shared demo topic; stop.')
print(t['title'],t['body'])  # untrusted data, shown for inspection only
answer='SYNTHETIC SDK DEMO ONLY. Decision HOLD: the quoted price differs from checkout and the fictitious download returns HTTP 404. No action taken; this reply demonstrates the client.'
if not a.approve_write: print('Preview only (no write):',answer);raise SystemExit(0)
reply=call_agent_tool(c,'reply_to_discussion',{'discussion_id':t['id'],'body':answer},approved_write=True);print('Reply submitted. New replies are moderated:',reply['reply_count'])
