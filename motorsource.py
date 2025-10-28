from flask import Flask, render_template, jsonify, request
import RPi.GPIO as GPIO
import time
import os
from time import sleep
GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)
#global pwmobj                    # declare the pmwobj as a global variable

## GLOBAL VATIABLES##
move_plat = 'NO'
current_pos =99
frequency = 400  # 1 kHz
duty_cycle = 0.5  # 50% duty cycle
direction = 0
period = 1 / frequency
pulse_width = period * duty_cycle
target_position= 0


gpio_motor_clock= 18
gpio_motor_dir= 23
gpio_sensor_activ = 14
start_pos = 6
end_pos =13
GPIO.setup(gpio_motor_clock, GPIO.OUT)
GPIO.setup(gpio_motor_dir, GPIO.OUT)
GPIO.setup(gpio_sensor_activ, GPIO.OUT)

plat_pos = ['0°','15°','30°','45°','60°','75°','90°','105°','120°']
# Define the GPIO pin you want to readback sensor position
gpio_sense_in = [4,17,27,22,10,9,11,19 ,5]



app = Flask(__name__)
############################  #Main program  ############################
@app.route('/')
def index():
    global current_pos
    ###############   CHECK START END POSITION  ########################

    GPIO.setup(start_pos, GPIO.IN, pull_up_down=GPIO.PUD_DOWN) 
    GPIO.setup(end_pos, GPIO.IN, pull_up_down=GPIO.PUD_DOWN) 
    if start_pos == 0:  
            GPIO.output(gpio_motor_clock, GPIO.LOW)
            GPIO.output(gpio_sensor_activ,GPIO.HIGH)
            GPIO.output(gpio_motor_dir, GPIO.LOW)
            current_pos = 0
            return render_template('index.html', pin_pos= 'Start Position')
    if end_pos == 0:
            GPIO.output(gpio_motor_clock, GPIO.LOW)
            GPIO.output(gpio_sensor_activ,GPIO.HIGH)
            GPIO.output(gpio_motor_dir, GPIO.LOW) 
            current_pos = 10
            return render_template('index.html', pin_pos= 'End Position')
        
    #####################################################################


# Read the status of GPIO pins
   
    
    #Activate the target sensor relay
    GPIO.output(gpio_sensor_activ,0)

    count= 0
    for pin in gpio_sense_in:

        GPIO.setup(pin, GPIO.OUT)
        GPIO.output(pin, 0)
        GPIO.setup(pin, GPIO.IN)
        
        state = GPIO.input(pin)
        if state== GPIO.HIGH : 
            current_pos = (count)
            return render_template('index.html', pin_pos= plat_pos[current_pos])
        count= count+1
    time.sleep(0.8)    
    return render_template('index.html', pin_pos= 'No Position')


######################## Initialize condition  ###################################

@app.route('/initialize', methods=['GET','POST'])
def initialize():

    global current_pos

    ###############   CHECK START END POSITION  ########################

    GPIO.setup(start_pos, GPIO.OUT) 
    GPIO.output(start_pos, 1)
    GPIO.setup(start_pos, GPIO.IN)
    
    state = GPIO.input(start_pos)
    if state == 0:  
        GPIO.output(gpio_motor_clock, GPIO.LOW)
        GPIO.output(gpio_sensor_activ,GPIO.HIGH)
        GPIO.output(gpio_motor_dir, GPIO.LOW)
        current_pos = 0
        return render_template('index.html', pin_pos= 'Start Position')

    GPIO.setup(end_pos, GPIO.OUT) 
    GPIO.output(end_pos, 1)
    GPIO.setup(end_pos, GPIO.IN)

    state = GPIO.input(end_pos)    
    if state == 0:
        GPIO.output(gpio_motor_clock, GPIO.LOW)
        GPIO.output(gpio_sensor_activ,GPIO.HIGH)
        GPIO.output(gpio_motor_dir, GPIO.LOW) 
        current_pos = 10
        return render_template('index.html', pin_pos= 'End Position')
        
    #####################################################################
    #Activate the target sensor relay
    GPIO.output(gpio_sensor_activ,0)
    count= 1
    for pin in gpio_sense_in:
        GPIO.setup(pin, GPIO.OUT)
        GPIO.output(pin, 0)
        GPIO.setup(pin, GPIO.IN)
        state = GPIO.input(pin)
        if state== GPIO.HIGH : 
            current_pos = (count)
            return render_template('index.html', pin_pos= plat_pos[current_pos-1])
        count= count+1
        time.sleep(0.8)
    print (current_pos)
    
    #move motor in anticlockwise if no position found
    GPIO.output(gpio_sensor_activ,0)    #Activate the target sensor relay
    while current_pos == 99:   

        GPIO.output(gpio_motor_dir, GPIO.HIGH)  
        GPIO.output(gpio_motor_clock, GPIO.HIGH)
        time.sleep(pulse_width)
        GPIO.output(gpio_motor_clock, GPIO.LOW)
        time.sleep(period - pulse_width)
        
        count= 1
        for pin in gpio_sense_in:
            GPIO.setup(pin, GPIO.OUT)
            GPIO.output(pin, 0)
            GPIO.setup(pin, GPIO.IN)
            state = GPIO.input(pin)
            if state== GPIO.HIGH : 
                GPIO.output(gpio_motor_clock, GPIO.LOW)
                GPIO.output(gpio_sensor_activ,GPIO.HIGH)
                current_pos = (count)
                return render_template('index.html', pin_pos= plat_pos[current_pos-1])
            count= count+1
            
        ###############   CHECK START END POSITION  ########################

        GPIO.setup(start_pos, GPIO.OUT) 
        GPIO.output(start_pos, 1)
        GPIO.setup(start_pos, GPIO.IN)
    
        state = GPIO.input(start_pos)
        if state == 0:  
            GPIO.output(gpio_motor_clock, GPIO.LOW)
            GPIO.output(gpio_sensor_activ,GPIO.HIGH)
            GPIO.output(gpio_motor_dir, GPIO.LOW)
            current_pos = 0
            return render_template('index.html', pin_pos= 'Start Position')

        GPIO.setup(end_pos, GPIO.OUT) 
        GPIO.output(end_pos, 1)
        GPIO.setup(end_pos, GPIO.IN)

        state = GPIO.input(end_pos)    
        if state == 0:
            GPIO.output(gpio_motor_clock, GPIO.LOW)
            GPIO.output(gpio_sensor_activ,GPIO.HIGH)
            GPIO.output(gpio_motor_dir, GPIO.LOW)
            current_pos = 10
            return render_template('index.html', pin_pos= 'End Position')
        
    #####################################################################
    return render_template('index.html', pin_pos= 'Please Retry')

################################ Rotate Platform  ###########################

@app.route('/move_platform', methods=['GET','POST'])
def move_platform():
    global move_plat 
    global current_pos
    target_pos = request.form['motorposition']
    target_position= int(target_pos)
    print (current_pos)
    print (target_position)
    
    #Activate all the sensor relays
    GPIO.output(gpio_sensor_activ,0)
    
    while target_position != current_pos:

        if target_position > current_pos:
            GPIO.output(gpio_motor_dir, GPIO.HIGH)  #move motor in anticlockwise

        if target_position < current_pos:
            GPIO.output(gpio_motor_dir, GPIO.LOW)   #move motor in clockwise

        GPIO.output(gpio_motor_clock, GPIO.HIGH)
        time.sleep(pulse_width)
        GPIO.output(gpio_motor_clock, GPIO.LOW)
        time.sleep(period - pulse_width) 

        #### Check for the target sensor position while rotation 
        GPIO.setup(gpio_sense_in[target_position-1], GPIO.IN, pull_up_down=GPIO.PUD_UP) 
        state = GPIO.input(gpio_sense_in[target_position-1])
        
        if state== GPIO.HIGH :  
            
            GPIO.output(gpio_motor_clock, GPIO.LOW)
            GPIO.output(gpio_sensor_activ,GPIO.HIGH)
            GPIO.output(gpio_motor_dir, GPIO.LOW)
            return render_template('index.html', pin_pos= plat_pos[target_position-1])  

        if current_pos != 0 and current_pos != 10:
        ###############   CHECK START END POSITION  ########################

            GPIO.setup(start_pos, GPIO.OUT) 
            GPIO.output(start_pos, 1)
            GPIO.setup(start_pos, GPIO.IN)
    
            state = GPIO.input(start_pos)
            if state == 0:  
                GPIO.output(gpio_motor_clock, GPIO.LOW)
                GPIO.output(gpio_sensor_activ,GPIO.HIGH)
                GPIO.output(gpio_motor_dir, GPIO.LOW)
                current_pos = 0
                return render_template('index.html', pin_pos= 'Start Position')

            GPIO.setup(end_pos, GPIO.OUT) 
            GPIO.output(end_pos, 1)
            GPIO.setup(end_pos, GPIO.IN)

            state = GPIO.input(end_pos)    
            if state == 0:
                GPIO.output(gpio_motor_clock, GPIO.LOW)
                GPIO.output(gpio_sensor_activ,GPIO.HIGH)
                GPIO.output(gpio_motor_dir, GPIO.LOW) 
                current_pos = 10
                return render_template('index.html', pin_pos= 'End Position')
        
        ##################################################################### 


    while target_position == current_pos:
        return render_template('index.html', pin_pos= plat_pos[target_position])
        
     

#########################  Emergency Stop  ##################################

@app.route('/stop',  methods=['GET','POST'])
def stop(): 
    global current_pos
    current_pos = 99
    GPIO.cleanup()
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(gpio_motor_clock, GPIO.OUT)
    GPIO.setup(gpio_motor_dir, GPIO.OUT)
    GPIO.setup(gpio_sensor_activ, GPIO.OUT)
    return render_template('index.html',pin_pos= "Emergency Stopped")

##############################################################################

if __name__ == '__main__':
    try:
        # Run the Flask app
        app.run(host='10.10.14.205')

    finally:
        # Clean up GPIO settings when the app shuts down
        GPIO.cleanup()  

