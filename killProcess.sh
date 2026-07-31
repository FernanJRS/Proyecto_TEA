#!/bin/bash
echo 3 > /home/fernan/TEA/estado.txt
sudo pkill -f verificarconexion.sh
sudo pkill -f monitorearip.sh
sudo killall ping
echo "" > informeTrafico.txt
