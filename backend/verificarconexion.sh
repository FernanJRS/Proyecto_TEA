#!/bin/bash
IP=$1
USER=$2

while true
	do 
		ping $1 >> /home/$2/TEA/data/datosconexion.txt
		sleep 1
	done
