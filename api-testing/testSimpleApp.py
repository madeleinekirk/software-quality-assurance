import unittest
from simpleApp import app
import platform

class TestSimpleApp(unittest.TestCase):

    def setUp(self):
        # test client lets me call the app without running the server
        self.client = app.test_client()

    # Tests to pass
    def test_ssp(self):
        response = self.client.get('/ssp')
        self.assertEqual(response.status_code, 200)
        self.assertIn('Secure Software Process', response.text)
 
    def test_vanity(self):
        response = self.client.get('/vanity')
        self.assertEqual(response.status_code, 200)
        self.assertIn('Madeleine Kirk', response.text)
 
    def test_mypython(self):
        response = self.client.get('/mypython')
        self.assertEqual(response.status_code, 200)
        # get the version here too so the test works on any computer
        self.assertIn(platform.python_version(), response.text)
 
    def test_csse(self):
        response = self.client.get('/csse')
        self.assertEqual(response.status_code, 200)
        self.assertIn('Department of Computer Science and Software Engineering', response.text)

    # tests to fail

    def test_post_not_allowed(self):
        # these are GET only so POST should give 405
        response = self.client.post('/ssp')
        self.assertEqual(response.status_code, 405)
 
    def test_uppercase_path(self):
        # routes are case sensitive so this should be 404
        response = self.client.get('/VANITY')
        self.assertEqual(response.status_code, 404)
 
    def test_trailing_slash(self):
        # one extra character on the path should be 404
        response = self.client.get('/csse/')
        self.assertEqual(response.status_code, 404)
 
    def test_misspelled_path(self):
        response = self.client.get('/mypyton')
        self.assertEqual(response.status_code, 404)
 
    def test_extra_query_string(self):
        # extra stuff in the url should just get ignored
        response = self.client.get('/ssp?x=1')
        self.assertEqual(response.status_code, 200)

if __name__ == '__main__':
    unittest.main(verbosity=2)