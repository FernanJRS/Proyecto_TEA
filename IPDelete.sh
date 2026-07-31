#!/bin/bash
ssh -T -o LogLevel=Error -i /home/fernan/.ssh/mikrotik_tea_key admin@192.168.56.121 'ip address remove 0'
