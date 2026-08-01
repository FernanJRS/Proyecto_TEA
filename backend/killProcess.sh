#!/bin/bash
USER=$1
echo 3 > /home/$1/TEA/data/estado.txt
sudo pkill -f backend/verificarconexion.sh
sudo pkill -f backend/monitorearip.sh
sudo killall ping
echo "" > data/informeTrafico.txt
