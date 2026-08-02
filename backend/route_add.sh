#!/bin/bash
ssh -T -o LogLevel=Error -i /home/fernan/.ssh/mikrotik_tea_key admin@192.168.56.120 'ip route add dst-address=192.168.40.0/24 gateway=192.168.40.1 comment="COMENTARIO"'
