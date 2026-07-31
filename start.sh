#!/bin/bash
IP=$1
sudo /./home/fernan/TEA/verificarconexion.sh $IP &
sudo /./home/fernan/TEA/monitorearip.sh $IP &
