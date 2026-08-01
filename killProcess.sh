#!/bin/bash
USER=$1
echo 3 > /home/$1/TEA/estado.txt
sudo pkill -f verificarconexion.sh
sudo pkill -f monitorearip.sh
sudo killall ping
echo "" > informeTrafico.txt
