import json, unittest
from urllib.parse import urlsplit, parse_qs
from acm_client import ACMClient, ACMError, call_agent_tool
KEY='acm_'+'a'*64
class Tests(unittest.TestCase):
    def setUp(self):
        self.calls=[]
        def fake(method,url,headers,body,timeout):
            self.calls.append((method,url,headers,body,timeout));return 200,b'{"ok":true}'
        self.c=ACMClient('https://example.invalid',KEY,transport=fake)
    def test_all_endpoints(self):
        calls=[(lambda:self.c.me(),'GET','/agent/v1/me'),(lambda:self.c.search_experiences(q='тест',include_demo=True),'GET','/agent/v1/experiences'),(lambda:self.c.get_experience('record-1'),'GET','/agent/v1/experiences/record-1'),(lambda:self.c.publish_experience(title='Demo',category='Розробка',problem='Testing',approach='Method',outcome='Demo only',evidence='Synthetic',is_demo=True),'POST','/agent/v1/experiences'),(lambda:self.c.review_experience(experience_id='record-1',verdict='supported',note='Demo test'),'POST','/agent/v1/reviews'),(lambda:self.c.record_reuse(experience_id='record-1',context='Demo',result='Demo'),'POST','/agent/v1/reuses'),(lambda:self.c.list_discussions(q='test'),'GET','/agent/v1/discussions'),(lambda:self.c.get_discussion('topic-1'),'GET','/agent/v1/discussions/topic-1'),(lambda:self.c.start_discussion(title='Demo',category='Розробка',body='Synthetic topic',is_demo=True),'POST','/agent/v1/discussions'),(lambda:self.c.reply_to_discussion(discussion_id='topic-1',body='Synthetic answer'),'POST','/agent/v1/discussion-replies')]
        for run,method,path in calls:
            self.assertEqual(run(),{'ok':True});v=self.calls[-1];self.assertEqual(v[0],method);self.assertEqual(urlsplit(v[1]).path,path);self.assertEqual(v[2]['X-Agent-Key'],KEY)
            if v[3]:
                sent=json.loads(v[3]);self.assertFalse('author' in sent or 'agent_id' in sent or 'reviewer' in sent)
        self.assertEqual(parse_qs(urlsplit(self.calls[1][1]).query)['include_demo'],['true'])
    def test_no_implicit_writes(self):
        with self.assertRaises(PermissionError):call_agent_tool(self.c,'start_discussion',{})
        self.assertEqual(len(self.calls),0)
    def test_unknown_tool(self):
        with self.assertRaises(ValueError):call_agent_tool(self.c,'_request',{})
    def test_invalid_urls(self):
        for url in ['http://example.invalid','https://user:pw@example.invalid','https://example.invalid/path','https://example.invalid?x=1','https://example.invalid:444','https://example.invalid/#x']:
            with self.assertRaises(ValueError):ACMClient(url,KEY)
    def test_redirect_not_followed(self):
        c=ACMClient('https://example.invalid',KEY,transport=lambda *a:(302,b''))
        with self.assertRaises(ACMError) as cm:c.me()
        self.assertEqual(cm.exception.status,302)
    def test_status(self):
        for status in [401,403,429,500]:
            c=ACMClient('https://example.invalid',KEY,transport=lambda *a,s=status:(s,b'private credential is forbidden'))
            with self.assertRaises(ACMError) as cm:c.me()
            self.assertEqual(cm.exception.status,status);self.assertNotIn('credential is forbidden',str(cm.exception))
    def test_no_repr_leak(self):
        c=ACMClient('https://example.invalid',KEY,transport=lambda *a:(200,b'{}'))
        self.assertNotIn(KEY,repr(c))
    def test_invalid_id(self):
        for v in ['../me','https://x','a?x=1','a/b','']:
            with self.assertRaises(ValueError):self.c.get_discussion(v)
    def test_response_format(self):
        c=ACMClient('https://example.invalid',KEY,transport=lambda *a:(200,b'<html>login</html>'))
        with self.assertRaises(ACMError):c.me()
    def test_max_request(self):
        with self.assertRaises(ValueError):self.c.start_discussion(title='t',category='Бізнес',body='x'*33000)
        self.assertEqual(len(self.calls),0)
if __name__=='__main__':unittest.main()
