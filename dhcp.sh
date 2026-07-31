#!/bin/bash
pool_ranges=$1
dhcp_name=$2
interface=$3
address=$4
gateway=$5
dns=$6

ssh -i /home/fernan/.ssh/mikrotik_tea_key admin@192.168.56.120 "ip pool add name=dhcp_pool ranges="+$1
ssh -i /home/fernan/.ssh/mikrotik_tea_key admin@192.168.56.120 "ip dhcp-server add name="+$2+" interface="+$3+" address-pool=dhcp_pool disable=no"
ssh -i /home/fernan/.ssh/mikrotik_tea_key admin@192.168.56.120 "ip dhcp-server network add address="+$4+" gateway="+$5+" dns-server="+$6
