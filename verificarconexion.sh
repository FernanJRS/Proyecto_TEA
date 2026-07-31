#!/bin/bash
IP=$1
while true
	do 
		ping $1 >> /home/fernan/TEA/datosconexion.txt
		sleep 1
	done
