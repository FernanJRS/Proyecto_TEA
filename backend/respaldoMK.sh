#!/bin/bash
USER=$1
ROUTER_IP=$2
KEY=$3
DEST=/home/fernan/TEA/Backups
FECHA=$(date +%Y%m%d_%H%M)

ssh -i "$3" $1@$2 "/system backup save name=backup_$FECHA"

sleep 5

scp -i "$3" $1@$2:backup_$FECHA.backup $DEST
