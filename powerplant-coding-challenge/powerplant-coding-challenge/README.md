# powerplant-coding-challenge


--------------------------------------------
New version comments:

- Fixed error: In the previous version when the endpoint was called with payload2 it outputted a response that had a powerplant with a P output below its Pmin. This has been fixed in this version. The algorithm now ensures that all powerplants operate within their defined Pmin and Pmax limits, and also is improved for other cases.

- Tests: There were added a series of tests to verify the correct behavior of the algorithm in different scenarios following the constraints. They are run using the command 'pytest'.

- Dockerfile: A Dockerfile was added to allow easy building and running of the application in a containerized environment. The instructions to build and run the Docker container are included below.
--------------------------------------------


## Building and Launching the API

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. Clone or navigate to the project directory:
   ```bash
   cd powerplant-coding-challenge/app
   ```

2. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   ```

3. Activate the virtual environment:
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```

4. Install dependencies:

   pip install -r requirements.txt


### Running the API

Start the FastAPI server using uvicorn:

```bash
uvicorn main:app --port 8888 --reload
```

--------------------------------------------

## Building and Launching the API in a docker container:
### Prerequisites
- Docker installed on your machine

### Building the Docker Image and running it:

1.  Build the Docker image:

docker build -t ms-powerplant .

2. Run the Docker container:

docker run -it -p 8888:8888 --name ms-powerplant ms-powerplant

3. Access the API health at:

http://0.0.0.0:8888/health

