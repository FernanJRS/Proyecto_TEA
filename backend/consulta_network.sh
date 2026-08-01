#!/bin/bash

IP=$1
USER=$2

ssh -i /home/$2/.ssh/mikrotik_tea_key admin@$1 "ip dhcp-server network print"
