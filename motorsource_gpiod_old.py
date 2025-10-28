from flask import Flask, render_template, jsonify, request
#import RPi.GPIO as GPIO
import gpiod
chip = gpiod.Chip('gpiochip4')
import time
import os
from time import sleep

## GLOBAL VATIABLES##

current_pos = 0
motor = "on"
frequency = 2000  # 1 kHz
duty_cycle = 0.5  # 50% duty cycle
direction = 0
period = 1 / frequency
pulse_width = period * duty_cycle
target_position= 0


#clock= 18
#dir= 23
#sens_act = 14
sens_in = [6,4,17,27,22,10,9,11,0,5,13]

motor_clk = chip.get_line(18)
motor_dir = chip.get_line(23)
sensor_act = chip.get_line(14)
#sensor_input = chip.get_line(sens_in)

motor_clk.request(consumer="CLK", type=gpiod.LINE_REQ_DIR_OUT)
motor_dir.request(consumer="DIRECTION", type=gpiod.LINE_REQ_DIR_OUT)
sensor_act.request(consumer="SENSOR_ACT", type=gpiod.LINE_REQ_DIR_OUT)
#sensor_input.request(consumer="SENSOR_IP", type=gpiod.LINE_REQ_DIR_IN)

# Define the GPIO pin you want to readback sensor position
plat_pos = ['START POS','0 DEG','15 DEG','30 DEG','45 DEG','60 DEG','75 DEG','90 DEG','105 DEG','120 DEG','END POS']

#Main program
app = Flask(__name__)


@app.route('/')
def index():
    # Read the status of GPIO pins
    global current_pos
    current_pos='No Position'
    count= 0
    
    for pin in sens_in:
        pin= chip.get_line(sens_in)
        pin.request(consumer="SENSOR_IP", type=gpiod.LINE_REQ_DIR_IN)
        state = pin.get_value()
        if state== 1 : 
            current_pos = (count+1)
            return render_template('index.html', pin_pos= plat_pos[current_pos])
        count= count+1
    time.sleep(0.8)    
    return render_template('index.html', pin_pos= 'No Position')

# Initialize condition

@app.route('/initialize', methods=['GET'])
def initialize():
    global current_pos
    
    #Activate the target sensor relay
    sensor_act.set_value(0)
    current_pos='No Position'
    count= 0
    
    for pin in sens_in:
        pin= chip.get_line(sens_in)
        pin.request(consumer="SENSOR_IP", type=gpiod.LINE_REQ_DIR_IN)
        state = pin.get_value()
        if state== 1 : 
            current_pos = (count+1)
            return render_template('index.html', pin_pos= plat_pos[current_pos])
        count= count+1
    time.sleep(0.8)  

    
    while current_pos == 'No Position':   
        
        sensor_act.set_value(0)
        motor_dir.set_value(1)
        motor_clk.set_value(1)
        time.sleep(pulse_width)
        motor_clk.set_value(0)
        time.sleep(period - pulse_width)

        for pin in sens_in:
            pin = chip.get_line(sens_in)
            pin.request(consumer="SENSOR_IP", type=gpiod.LINE_REQ_DIR_IN)
            state = pin.get_value()
            if state== 1 : 
                current_pos = (count+1)
                return render_template('index.html', pin_pos= plat_pos[current_pos])
            count= count+1
            break
        time.sleep(0.8)
            
    
    return render_template('index.html', pin_pos= 'PLEASE RETRY')   

# Rotate Platform

@app.route('/move_platform', methods=['GET','POST'])
def move_platform():
     
    global current_pos
    target_pos = request.form['motorposition']
    target_position= int(target_pos)
    
    #Activate all the sensor relays
    sensor_act.set_value(0)
       
    
    while target_position > current_pos:

        print (current_pos)
        print (target_position)

            
        motor_dir.set_value(1)
        motor_clk.set_value(1)
        time.sleep(pulse_width)
        motor_clk.set_value(0)
        time.sleep(period - pulse_width)
        pin = sens_in[target_position-1]
        pin = chip.get_line(sens_in)
        pin.request(consumer="SENSOR_IP", type=gpiod.LINE_REQ_DIR_IN)
        state = pin.get_value()
        if state== 1:  
            motor_clk.set_value(0)
            sensor_act.set_value(1)
            return render_template('index.html', pin_pos= plat_pos[target_position])
           
            

    while target_position < current_pos:
            
        print (current_pos)
        print (target_position)

            
        motor_dir.set_value(0)
        motor_clk.set_value(1)
        time.sleep(pulse_width)
        motor_clk.set_value(0)
        time.sleep(period - pulse_width)

        pin = sens_in[target_position-1]
        pin = chip.get_line(sens_in)
        pin.request(consumer="SENSOR_IP", type=gpiod.LINE_REQ_DIR_IN)
        state = pin.get_value()
        if state== 1:  
            motor_clk.set_value(0)
            sensor_act.set_value(1)
            return render_template('index.html', pin_pos= plat_pos[target_position])
            

    while target_position == current_pos:
        motor_clk.set_value(0)
        sensor_act.set_value(1)    
        break
        
    return render_template('index.html', pin_pos= plat_pos[target_position])  

    
@app.route('/stop',  methods=['GET','POST'])
def stop(): 

    motor_clk.set_value(0)
    sensor_act.set_value(1)
    return render_template('index.html')


if __name__ == '__main__':
    try:
        # Run the Flask app
        app.run(host='10.10.14.63')
    finally:
        motor_clk.release() 
        motor_dir.release()
        sensor_act.release() 
       