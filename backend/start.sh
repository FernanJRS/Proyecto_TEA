#!/bin/bash
IP=$1
USER=$2

sudo /./home/$2/TEA/backend/verificarconexion.sh $1 $2 &
sudo /./home/$2/TEA/backend/monitorearip.sh $1 $2 &
