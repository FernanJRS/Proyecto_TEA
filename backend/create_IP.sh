#!/bin/bash
ssh -T -o LogLevel=Error -i /home/fernan/.ssh/mikrotik_tea_key admin@192.168.56.120 'ip address add address=192.168.56.122/24 interface=ether4 comment=LAN-R1'
