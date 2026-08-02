#!/bin/bash
ssh -T -o LogLevel=Error -i /home/fernan/.ssh/mikrotik_tea_key admin@192.168.56.120 'ip pool add name=pool_TEST ranges=192.168.56.130-192.168.56.140'
ssh -T -o LogLevel=Error -i /home/fernan/.ssh/mikrotik_tea_key admin@192.168.56.120 'ip dhcp-server add name=TEST interface=ether4 address-pool=pool_TEST disabled=no'
ssh -T -o LogLevel=Error -i /home/fernan/.ssh/mikrotik_tea_key admin@192.168.56.120 'ip dhcp-server network add address=192.168.56.0 gateway=192.168.56.1 dns-server=8.8.8.8'
