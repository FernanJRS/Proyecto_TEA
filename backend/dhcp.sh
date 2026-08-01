#!/bin/bash
ssh -T -o LogLevel=Error -i /home/fernan/.ssh/mikrotik_tea_key admin@192.168.56.120 'ip pool add name=dhcp_pool_DHCP-DHCP ranges=192.168.56.170-192.168.56.179'
ssh -T -o LogLevel=Error -i /home/fernan/.ssh/mikrotik_tea_key admin@192.168.56.120 'ip dhcp-server add name=DHCP-DHCP interface=ether1 address-pool=dhcp_pool disabled=no'
ssh -T -o LogLevel=Error -i /home/fernan/.ssh/mikrotik_tea_key admin@192.168.56.120 'ip dhcp-server network add address=192.168.56.0 gateway=192.168.56.1 dns-server=1.1.1.1'
