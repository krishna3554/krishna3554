"""Offline behavioral tests: pagination, data honesty and failure preservation."""
import json
from datetime import date,timedelta
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import update_profile as u

class UpdaterTests(unittest.TestCase):
    def test_repository_pagination(self):
        with patch.object(u,'fetch',side_effect=[[{'name':str(i)} for i in range(100)],[{'name':'last'}]]) as fetch:
            self.assertEqual(len(u.repositories()),101)
            self.assertIn('page=2',fetch.call_args.args[0])

    def test_future_days_and_missing_data_not_faked(self):
        today=date(2026,12,20)
        source=u.contribution_assets(None,today,'unavailable')['assets/contributions-dark.svg']
        self.assertIn('data unavailable',source)
        self.assertIn('future day',source)
        self.assertNotIn('0 contributions',source)

    def test_real_counts_and_snake_use_only_active_days(self):
        today=date(2026,12,20);start=u.window(today)
        counts={(start+timedelta(days=i)).isoformat():0 for i in range((today-start).days+1)}
        counts[start.isoformat()]=3;counts[today.isoformat()]=2
        out=u.contribution_assets(counts,today,'test')
        self.assertIn('5 contributions',out['assets/contributions-light.svg'])
        self.assertIn('animateMotion',out['assets/snake-dark.svg'])
        self.assertIn('2026-12-20: 2 contributions',out['assets/contributions-dark.svg'])

    def test_incomplete_graphql_response_fails_instead_of_zero_fill(self):
        payload={'data':{'user':{'contributionsCollection':{'contributionCalendar':{'weeks':[]}}}}}
        with patch.object(u,'fetch',return_value=payload):
            with self.assertRaises(ValueError):u.fetch_contributions(date(2026,12,20))

    def test_public_calendar_requires_exact_tooltip_counts(self):
        parser=u.CalendarHTML()
        parser.feed('<td data-date="2026-12-20" id="day"></td><tool-tip for="day">1,234 contributions on December 20th.</tool-tip>')
        self.assertEqual(parser.counts(),{'2026-12-20':1234})
        missing=u.CalendarHTML();missing.feed('<td data-date="2026-12-20" id="day"></td>')
        with self.assertRaises(ValueError):missing.counts()

    def test_invalid_asset_keeps_entire_previous_batch(self):
        with tempfile.TemporaryDirectory() as folder,patch.object(u,'ROOT',Path(folder)):
            path=Path(folder)/'assets/keep.svg';path.parent.mkdir();path.write_text('previous')
            with self.assertRaises(Exception):u.commit_files({'assets/keep.svg':'<svg>','data/stats.json':'{}'})
            self.assertEqual(path.read_text(),'previous')
            self.assertFalse((Path(folder)/'data/stats.json').exists())

    def test_partial_write_failure_rolls_back(self):
        with tempfile.TemporaryDirectory() as folder,patch.object(u,'ROOT',Path(folder)):
            a=Path(folder)/'a.json';b=Path(folder)/'b.json';a.write_text('{"old":1}');b.write_text('{"old":2}')
            original=Path.replace;calls=[]
            def fail_second(src,dst):
                calls.append(dst)
                if len(calls)==2:raise OSError('simulated disk failure')
                return original(src,dst)
            with patch.object(Path,'replace',fail_second):
                with self.assertRaises(OSError):u.commit_files({'a.json':'{"new":1}','b.json':'{"new":2}'})
            self.assertEqual(json.loads(a.read_text()),{'old':1})
            self.assertEqual(json.loads(b.read_text()),{'old':2})

    def test_language_totals_exclude_forks_and_archived_repos(self):
        repo=[{'name':'own','fork':False,'pushed_at':'2026-12-20'},{'name':'fork','fork':True},{'name':'archive','archived':True}]
        with patch.object(u,'repositories',return_value=repo),patch.object(u,'fetch',return_value={'Python':100}) as get:
            files=u.stats()
            self.assertEqual(get.call_count,1)
            data=json.loads(files['data/stats.json'])
            self.assertEqual(data['repository_count'],1)
            self.assertEqual(data['language_bytes'],{'Python':100})

if __name__=='__main__':unittest.main()
