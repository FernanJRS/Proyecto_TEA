#!/bin/bash
ssh -T -o LogLevel=Error -i /home/fernan/.ssh/mikrotik_tea_key admin@192.168.56.121 'ip route add dst-address=192.168.20.0/24 gateway=192.168.20.1 comment="Esto es una prueba"'
