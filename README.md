# Autonomous Monitoring System for Kombucha Fermentation

## Project Structure
The software is divided into three key Python scripts. f

## 1. `logic.py` (Core Hardware & Process Control)

This script is the source for the hardware interaction and defines the fundamental image capture sequence and logic.
Important changes which need to be made are the addition of the number of used LEDs. 

## 2. `autonomous.py` (Cron Job Scheduler)

This is the non-interactive script designed for scheduled, hands-off execution.

## 3. `dashboard.py` (Streamlit Web Interface)

The dashboard provides a local web interface for testing porpuses.

