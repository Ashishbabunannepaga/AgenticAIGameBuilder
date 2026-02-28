# Use an official Python runtime as a parent image
FROM python:3.10-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container
COPY requirements.txt .

# Install packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the code and the .env file into the container
COPY agent.py .
COPY .env .

# Create an output directory
RUN mkdir -p output

# Command to run the agent
CMD ["python", "agent.py"]