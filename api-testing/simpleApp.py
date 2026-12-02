from flask import Flask, request, jsonify
import platform

app = Flask(__name__)

# Define the root endpoint for GET requests
@app.route('/', methods=['GET'])
def home():
    return "<h1>Welcome to a Simple Flask API!</h1>"

# Define an endpoint for POST requests
@app.route('/greet', methods=['POST'])
def greet_user():
    # Check if the request body is valid JSON
    if not request.json or 'name' not in request.json:
        return jsonify({"error": "Bad Request: 'name' key is missing"}), 400

    name = request.json['name']
    response = {"message": f"Hello, {name}! This is your first RESTful service."}
    return jsonify(response), 200

# Define an endpoint for GET requests
@app.route('/sqa', methods=['GET'])
def greetSQA():
    return "<h1>Welcome to the SQA course!</h1>"

# shows Secure Software Process
@app.route('/ssp', methods=['GET'])
def ssp():
    return "<h1>Secure Software Process</h1>"
 
# shows my full name
@app.route('/vanity', methods=['GET'])
def vanity():
    return "<h1>Madeleine Kirk</h1>"
 
# shows the python version on my computer
@app.route('/mypython', methods=['GET'])
def mypython():
    version = platform.python_version()
    return "<h1>" + version + "</h1>"
 
# shows the department name
@app.route('/csse', methods=['GET'])
def csse():
    return "<h1>Department of Computer Science and Software Engineering</h1>"

if __name__ == '__main__':
    app.run(debug=True)
