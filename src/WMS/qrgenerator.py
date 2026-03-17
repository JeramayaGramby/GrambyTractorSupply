#################################################
'''
| Brand          | Code |
| -------------- | ---- |
| Milwaukee      | MW   |
| DeWalt         | DW   |
| Ryobi          | RY   |
| Makita         | MK   |
| Bosch          | BO   |
| Ridgid         | RD   |
| Craftsman      | CM   |
| Kobalt         | KB   |
| Porter Cable   | PC   |
| Metabo         | MT   |
| Skil           | SK   |
| Black & Decker | BD   |
| Ego            | EG   |
| Greenworks     | GW   |
| Husqvarna      | HQ   |
| Stihl          | ST   |
| Echo           | EC   |


| Tool              | Code |
| ----------------- | ---- |
| Drill             | DR   |
| Impact Driver     | IM   |
| Hammer Drill      | HD   |
| Circular Saw      | CS   |
| Reciprocating Saw | RS   |
| Miter Saw         | MS   |
| Table Saw         | TS   |
| Grinder           | GR   |
| Sander            | SD   |
| Router            | RT   |
| Planer            | PL   |
| Jigsaw            | JS   |
| Nail Gun          | NG   |
| Staple Gun        | SG   |
| Air Compressor    | AC   |
| Pressure Washer   | PW   |
| Chainsaw          | CH   |
| Leaf Blower       | LB   |
| Hedge Trimmer     | HT   |
| String Trimmer    | ST   |
| Heat Gun          | HG   |
| Rotary Tool       | RO   |
| Oscillating Tool  | OT   |
| Shop Vacuum       | SV   |
| Flamethrower      | FT   |
| Snow Blower       | SB   |
| Lawn Mower        | LM   |
| Auger             | AG   |
| Jackhammer        | JK   |
'''
#################################################
import os
import pandas as pd
import random
import sys
import logging
from datetime import datetime, timedelta
import segno
from typing import List, Dict, Tuple, Optional, Any
from decouple import config

logging.basicConfig(level=logging.INFO, 
                    stream=sys.stdout, 
                    format='%(asctime)s - %(levelname)s - %(message)s', 
                    datefmt='%Y_%m_%d %H:%M:%S')

#Make sure the directory is local and you use decouple config to set the path in .env file
QR_DIR = config("QR_DIR")

if not os.path.exists(QR_DIR):
    os.makedirs(QR_DIR)


def generate_pallet_qr(pallet_id: str, item_count: int, intake_date: str) -> Dict[str, Any]:
    try:
        assert len(pallet_id) > 0, logging.error("Pallet ID must not be empty")
        assert 1 <= item_count <= 999, logging.error("Item count must be between 1 and 999")
        assert isinstance(intake_date, str | datetime) and len(intake_date) > 0, logging.error("Intake date must be a non-empty string")
        
        if not isinstance(intake_date, datetime):
            datetime.strptime(intake_date, "%Y_%m_%d_%H_%M_%S")
    
        payload: str = f"PL|P:{pallet_id}|C:{item_count}|D:{intake_date}"
        logging.info(f"Generating pallet QR code with payload: {payload}")

        filename: str = f"{QR_DIR}/pallet_{pallet_id}.png"
        logging.info(f"Saving pallet QR code to: {filename}")

        qr: segno.QRCode = segno.make(payload, error='h')
        qr.save(filename, scale=8)
        logging.info(f"Pallet QR code saved successfully: {payload} -> {filename}")

        return {
            "payload": payload,
            "file": filename
        }
    
    except Exception as e:
        logging.error(f"Error generating pallet QR code: {e}")
        return {
            "payload": None,
            "file": None
        }


def generate_item_qr(tool_code: str, pallet_id: str, item_number: int) -> Dict[str, Any]:
    try:
        assert 1 <= item_number <= 999, logging.error("Item number must be between 1 and 999")
        assert len(pallet_id) > 0, logging.error("Pallet ID must not be empty")
        item_id: str = f"{pallet_id}-{item_number:03d}"

        assert isinstance(tool_code, str) and len(tool_code) == 4, logging.error("Tool code must be 4 characters long")
        
        payload: str = f"IT|T:{tool_code}|P:{pallet_id}|I:{item_number:03d}"

        filename: str = f"{QR_DIR}/item_{item_id}.png"

        qr: segno.QRCode = segno.make(payload, error='h')
        qr.save(filename, scale=6)
        
        return {
            "item_id": item_id,
            "payload": payload,
            "file": filename
        }

    except Exception as e:
        print(f"Error generating item QR code: {e}")
        return {
            "item_id": None,
            "payload": None,
            "file": None
        }
