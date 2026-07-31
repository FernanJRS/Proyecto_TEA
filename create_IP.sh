#!/bin/bash
ssh -o StrictHostKeyChecking=no -i /home/fernan/.ssh/mikrotik_tea_key fernan@192.168.56.120 'ip address add address=192.168.56.118/24 interface=ether4 comment=LAN1-R1'
