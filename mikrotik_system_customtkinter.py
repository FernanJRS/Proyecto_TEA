# Developer: Universidad
import customtkinter as ctk
from tkinter import messagebox, END
from PIL import Image
import os
import subprocess
import time

# Configuración de apariencia
ctk.set_appearance_mode("light")       # "dark", "light" o "system"
ctk.set_default_color_theme("dark-blue")   # "blue", "green", "dark-blue"

# Crear Ventana
v0 = ctk.CTk()
v0.title("CONTROL MIKROTIK ROUTER")
v0.geometry("900x570+300+200")

# Definir tipo de fuente
text_1 = ctk.CTkFont(family="Arial", size=20, weight="bold")
text_2 = ctk.CTkFont(family="Helvetica", size=16, weight="bold")
text_3 = ctk.CTkFont(family="Roboto", size=14)

global IP, IP_Conx, Route, linux_password, linux_user

linux_user = "fernan"
linux_password = '1234567'
IP = "192.168.56.120"
conexion = "ssh -T -o LogLevel=Error -i /home/"+linux_user+"/.ssh/mikrotik_tea_key admin@"+IP+" "

# Función para crear áreas de visualización

def placeArea(window, width, height, place_x, place_y, text):
    # CTkTextbox usa píxeles, no caracteres como ScrolledText.
    # Se hace una conversión aproximada para respetar los tamaños originales.
    px_width = width * 7
    px_height = height * 20
    area = ctk.CTkTextbox(window, width=px_width, height=px_height,
                          border_width=1, border_color="#000000")
    area.place(x=place_x, y=place_y)
    area.insert(END, text)


# Leer Nombre Router

def read_routerName(value = 1):
    os.system(conexion + '"system identity print" > data/name.txt')
    valor_name = subprocess.check_output("cat /home/"+linux_user+"/TEA/data/name.txt", shell=True)

    if value == 0:
        return valor_name
    else:
        placeArea(v0, 65, 15, 50, 200, valor_name)
        

# Leer IPs disponibles en cada interfaz del Router

def read_ip():
    os.system(conexion + '"ip address print" > data/informeRed.txt')
    valor = subprocess.check_output("sudo cat /home/"+linux_user+"/TEA/data/informeRed.txt", shell=True)
    placeArea(v0, 65, 15, 50, 200, valor)

# Funciones de Utilidad

def clean():
    name.set('')


def clean2():
    ipaddress.set('')
    interface.set('')
    comment.set('')


def refrescar_combobox():
    value = getInterfaces().split()
    cmb1.configure(values=value)

    if value:
        cmb1.set(value[0])
    else:
        cmb1.set("")

def route_exists(address):
    os.system(conexion + "':put ([:len [/ip route find where dst-address=" + '"' + address + '"' + "]] > 0)'"
              + ' > data/route_check.txt')
    valor = subprocess.check_output("sudo cat /home/"+linux_user+"/TEA/data/route_check.txt", shell=True, text=True)
    return valor.strip().lower() == "true"


# Zona Funciones para obtener datos

def getDNS():
    os.system(conexion + "':put [/ip dns get servers]'" + ' > data/dns.txt')
    valor = subprocess.check_output("sudo cat /home/"+linux_user+"/TEA/data/dns.txt", shell=True, text=True)
    return valor.replace(';',',').strip()

def getInterfaces():
    os.system(conexion + "':foreach i in=[/ip address find] do={ :put [/ip address get $i interface] }'"
              + ' > data/interfaces.txt')
    valor = subprocess.check_output("sudo cat /home/"+linux_user+"/TEA/data/interfaces.txt", shell=True, text=True)
    return valor

def getIPs():
    os.system(conexion + "':foreach i in=[/ip address find] do={ :put [/ip address get $i address] }'"
              + ' > data/IPs.txt')
    valor = subprocess.check_output("sudo cat /home/"+linux_user+"/TEA/data/IPs.txt", shell=True, text=True)
    return valor

def getDHCPServers():
    os.system(conexion + "':foreach i in=[/ip dhcp-server find] do={ :put [/ip dhcp-server get $i name] }'"
              + ' > data/dhcpServers.txt')
    valor = subprocess.check_output("sudo cat /home/"+linux_user+"/TEA/data/dhcpServers.txt", shell=True, text=True)
    return valor

def getRoutes():
    os.system(conexion +
              "':foreach i in=[/ip route find] do={ :put ([/ip route get $i dst-address] . \"|GW:\" . [/ip route get $i gateway]) }'"
              + ' > data/routes.txt')
    valor = subprocess.check_output("sudo cat /home/"+linux_user+"/TEA/data/routes.txt", shell=True, text=True)
    return valor

def getInterfacesAvailabes():
    os.system(conexion + "':foreach i in=[/interface find] do={ :put [/interface get $i name] }'"
              + ' > data/interfaces_availables.txt')
    valor = subprocess.check_output("sudo cat /home/"+linux_user+"/TEA/data/interfaces_availables.txt", shell=True, text=True)
    return valor

# -------------------------------- Eliminar IP --------------------------------

def EvaluarCombo1():
    print("Evaluando opcion del combo EliminarIP")
    cmbValue = str(cmb1.get())

    if cmbValue == "":
        messagebox.showerror("OPCIÓN INVALIDA", message="No se ha seleccionado una interfaz")
        return
    
    listInterfaces = getInterfaces().split()
    map_inter = {inter: indice for indice, inter in enumerate(listInterfaces)}
    
    listIPs = getIPs().split()
    map_ip = {ip: indice for ip, indice in enumerate(listIPs)}
    
    flag = map_inter[cmbValue]
    ip_deleted = map_ip[int(flag)]
    
    enc = '#!/bin/bash'
    tab = " "
    cs = "'"
    com1 = "ip address remove "
    cadena1 = (str(conexion) + '' + str(cs) + '' + str(com1) + '' + str(flag) + '' + str(cs))
    os.system("sudo echo 1 > /home/"+linux_user+"/TEA/IPDelete.sh")
    os.system("sudo chmod -R 777 /home/"+linux_user+"/TEA/IPDelete.sh")

    pf = open("/home/"+linux_user+"/TEA/IPDelete.sh", "w")
    pf.write(enc)
    pf.write("\n")
    pf.write(cadena1)
    pf.write("\n")
    pf.close()

    # Pausa estrategica
    time.sleep(0.2)

    # Verificar que la IP a borrar no sea la conexión al Router
    ip_not_removable = IP
    ip_actual = ip_deleted.split('/')[0]

    if ip_not_removable == ip_actual:
        messagebox.showerror("ERROR", message="No se puede borrar la IP que maneja la conexión con el router")
        return

    # Validar respuesta del usuario
    validar = messagebox.askyesno("ELIMINAR IP", message="¿Está seguro de eliminar la interfaz "+str(cmbValue)+" con IP "+str(ip_deleted)+"?")

    if not validar:
        return
    
    # Ejecutar el programa
    success = os.system("echo %s|sudo -S %s" % (linux_password,'sudo /./home/'+linux_user+'/TEA/IPDelete.sh'))

    ips_actuales = getIPs().split()

    # Si no se borra mostrar mensaje de error
    if ip_deleted in ips_actuales or success == 1:
        messagebox.showerror("ERROR", message="No se ha podido borrar la IP address")
        return
        
    messagebox.showinfo("INFO", message="Eliminacion correcta de IP address")
    refrescar_combobox()
    read_ip()
    

# -------------------------------- Agregar Nombre del Router --------------------------------

def setNameRouter():
    print("Asignando Nombre al Router")

    n = str(name.get())
    enc = '#!/bin/bash'
    tab = " "
    cs = "'"
    com1 = "system identity set name="

    cadena1 = (str(conexion) + '' + str(tab) + '' + str(cs) + '' + str(com1) + '' + str(n) + '' + str(cs))

    os.system("sudo echo 1 > /home/"+linux_user+"/TEA/backend/routername.sh")
    os.system("sudo chmod -R 777 /home/"+linux_user+"/TEA/backend/routername.sh")

    pf = open("/home/"+linux_user+"/TEA/backend/routername.sh", "w")
    pf.write(enc)
    pf.write("\n")
    pf.write(cadena1)
    pf.write("\n")
    pf.close()

    # pausa estratégica
    time.sleep(0.2)

    # Ejecutar el programa
    success = os.system("echo %s|sudo -S %s" % (linux_password,'sudo /./home/'+linux_user+'/TEA/backend/routername.sh'))

    # El nombre guardado en el archivo name.txt viene codificado
    # Decodificar para comparar con el nombre del router y validar si se actualizó
    name_saved_coded = read_routerName(value = 0).decode('utf-8').strip()
    name_saved_decoded = name_saved_coded.split('name:')[-1].strip()

    # Si no se actualiza mostrar mensaje de error
    if success == 1 or not(n == str(name_saved_decoded)):
        messagebox.showerror("ERROR", message="NO SE HA PODIDO AGREGAR EL NOMBRE")
        return
    
    messagebox.showinfo("INFO", message="Nombre Agregado Exitosamente")
    clean()


# ------------------------------------- Guardar IP -------------------------------------

def save_IP():
    print("Guardando IP Address")
    ip = str(ipaddress.get())
    inter = str(interface.get())
    comm = str(comment.get())
    enc = '#!/bin/bash'
    tab = " "
    cs = "'"
    com1 = "ip address add address="
    com2 = 'interface='
    com3 = 'comment='

    os.system("sudo echo 1 > /home/"+linux_user+"/TEA/backend/create_IP.sh")
    os.system("sudo chmod -R 777 /home/"+linux_user+"/TEA/backend/create_IP.sh")

    cadena1 = (str(conexion) + str(cs) + '' + str(com1) + '' + str(ip) + '' + str(tab)
               + '' + str(com2) + str(inter) + '' + str(tab) + '' + str(com3) + '' + str(comm) + '' + str(cs))

    pf1 = open("/home/"+linux_user+"/TEA/backend/create_IP.sh", "w")
    pf1.write(enc)
    pf1.write("\n")
    pf1.write(cadena1)
    pf1.write("\n")
    pf1.close()

    # pausa estratégica
    time.sleep(0.2)

    # Ejecutar el programa
    success = os.system("echo %s|sudo -S %s" % (linux_password,'sudo /./home/'+linux_user+'/TEA/backend/create_IP.sh'))

    # Verificar si existe IP con la misma máscara o sin ella
    list_ip = getIPs().split()
    list_ip_without_mask = [ip.split('/')[0] for ip in list_ip]
    #print(list_ip_without_mask)

    # Verificar que se guarda la información en el router
    if success == 1 or (ip not in (list_ip) and ip not in (list_ip_without_mask)):
        messagebox.showerror("ERROR", message="No se ha podido guardar la IP correctamente. Verifique los datos y la conexión")
        return
        
    messagebox.showinfo("INFO", message="Dirección IPV4 Configurada con Éxito")
    clean2()
    refrescar_combobox()
    read_ip()


# ------------------------------------- Seleccionar IP -------------------------------------

def select_IP():
    print("Seleccionando IP Address")
    v2 = ctk.CTkToplevel()
    v2.title("SELECCIONAR IP")
    v2.geometry("250x200+600+400")

    listIPs = getIPs().split()

    combo2 = ctk.StringVar()
    cmb2 = ctk.CTkComboBox(v2, variable=combo2, values=listIPs, width=220).place(x=15, y=60)

    # Función que permite monitorear las IPs asiganadas al router de manera dinámica
    def OpenMonitoreo():
        if str(combo2.get()):
            IP_Conx = str(combo2.get().split('/')[0])
            listInterfaces = getInterfaces().split()
            IPs = getIPs().split()
            
            listIPs_search = [ip.split('/')[0] for ip in IPs]
            map_IP = {indice: IP for indice, IP in enumerate(listIPs_search)}
            map_inter = {indice: inter for indice, inter in enumerate(listInterfaces)}
            
            value = next((k for k, v in map_IP.items() if v == IP_Conx), None)
            ether = map_inter[value]
            
            v2.destroy()
            Monitoreo(IP_Conx, ether)
        else:
            messagebox.showinfo("INFO", message="No se ha seleccionado una IP", parent=v2)

    btn_monitoreo = ctk.CTkButton(v2, text="Seleccionar IP", fg_color="black",
                                  text_color="blue", command=OpenMonitoreo, font=text_2)
    btn_monitoreo.place(x=60, y=110)


#  ------------------------------------- Monitoreo ---------------------------------->

def Monitoreo(IP_Conx, ether):
    print("Abriendo Monitoreo")
    v1 = ctk.CTkToplevel()
    v1.title("Monitoreo IP ICMP")
    v1.geometry("700x480+350+270")
    v1.attributes('-topmost', True)
    v1.grab_set()

    # CTkImage envuelve una imagen de PIL y escala bien en pantallas HighDPI
    icon_size = (128, 128)
    img_on = ctk.CTkImage(light_image=Image.open("assets/on.gif"), size=icon_size)
    img_off = ctk.CTkImage(light_image=Image.open("assets/off.gif"), size=icon_size)
    img_gris = ctk.CTkImage(light_image=Image.open("assets/gris.gif"), size=icon_size)

    os.system("echo %s|sudo -S %s" % (linux_password,'sudo /./home/'+linux_user+'/TEA/backend/killProcess.sh ' + str(linux_user)))

    # Función que permite actualizar el botón mostrado en el monitoreo
    def update1():
        pf = open("/home/"+linux_user+"/TEA/data/estado.txt", "r")
        
        foreground_color="#3B3B3B"
        hover_color="#525252"
        
        for linea in pf:
            campo = linea.split("\n")
            campof = campo[0]

            if campof == "1":
                ctk.CTkButton(v1, image=img_on, text="", fg_color=foreground_color, hover_color=hover_color,
                              border_width=1, border_color="#000000").place(x=500, y=200)
                v1.after(1000, update1)
            if campof == "0":
                ctk.CTkButton(v1, image=img_off, text="", fg_color=foreground_color, hover_color=hover_color,
                              border_width=1, border_color="#000000").place(x=500, y=200)
                v1.after(1000, update1)
            if campof == "3":
                ctk.CTkButton(v1, image=img_gris, text="", fg_color=foreground_color, hover_color=hover_color,
                              border_width=1, border_color="#000000").place(x=500, y=200)
                v1.after(1000, update1)

    update1()

    # Consultar lista de interfaces
    listInterfaces = getInterfaces().split()
    map_inter = {inter: indice for indice, inter in enumerate(listInterfaces)}
    index = map_inter[ether]

    timerID = None

    # Función para leer el tráfico de entrada/salida de la interfaz
    def read_trafico():
        global timerID
        os.system(conexion + '"interface print where name='+ether+'" > data/informeTrafico.txt')
        os.system(conexion + '"interface monitor-traffic interface='+ether+' once" >> data/informeTrafico.txt')
        valor = subprocess.check_output("sudo cat /home/"+linux_user+"/TEA/data/informeTrafico.txt", shell=True)
        placeArea(v1, 65, 18, 5, 90, valor)
        timerID = v1.after(1000,read_trafico)

    estado_var = ctk.StringVar(value="")
    lbl_estado = ctk.CTkLabel(v1, text="Estado: ", font=text_3).place(x=20, y=40)
    txt_estado = ctk.CTkEntry(v1, textvariable=estado_var, state="readonly", width=150).place(x=75,y=40)
    lbl_ether = ctk.CTkLabel(v1, text="Interface: "+ether, font=text_2,
                             fg_color="green", text_color="white", width=150).place(x=320, y=40)
    lbl_IP = ctk.CTkLabel(v1, text="IP: "+IP_Conx, font=text_2,
                             fg_color="blue", text_color="white", width=150).place(x=500, y=360)

    # Variable que registrará el evento cuando se utilice v1.after()
    timerID_2 = None

    # Función para actualizar TextBox que muestra el estado de la interfaz
    def checkEstado():
        global timerID_2
        os.system(conexion +
                  "':if ([interface get [find name="+'"'+ether+'"'+"] running]) do={:put "+'"'+'ACTIVO'+'"'
                  +"} else={:put "+'"'+'INACTIVO'+'"'+"}'" + " > data/interface_estado.txt")
        estado_var.set(subprocess.check_output("sudo cat /home/"+linux_user+"/TEA/data/interface_estado.txt", shell=True))
        timerID_2 = v1.after(1000,checkEstado)

    # Función para la información que se mostrará dependiendo del valor del CheckBox
    def EvaluarCheck1():
        ch = str(check1.get())
        global timerID, timerID_2
        if ch == "1":
            success = os.system("echo %s|sudo -S %s" % (linux_password,"sudo /./home/"+linux_user+"/TEA/backend/start.sh " + str(IP_Conx) + ' ' + str(linux_user) + " &"))
            read_trafico()
            checkEstado()
            messagebox.showinfo("INFO", message="--------SERVICIO ACTIVADO--------", parent=v1)
        if ch == "0":
            success = os.system("echo %s|sudo -S %s" % (linux_password,'sudo /./home/'+linux_user+'/TEA/backend/killProcess.sh ' + str(linux_user)))
            v1.after_cancel(timerID)
            v1.after_cancel(timerID_2)
            messagebox.showinfo("INFO", message="--------SERVICIO DESACTIVADO--------", parent=v1)

    # Check Box para habilitar monitoreo
    global check1
    check1 = ctk.StringVar(value="0")
    ck1 = ctk.CTkCheckBox(v1, variable=check1, text="Enable/Disable", onvalue="1", offvalue="0", command=EvaluarCheck1)
    ck1.place(x=515, y=150)

    # Función que servirá para que no se pueda cerrar la ventana con el servicio activo
    def on_closing_monitoreo():
        if check1.get() == "1":
            messagebox.showwarning("WARNING",
                                   message="NO SE PUEDE CERRAR LA VENTANA MIENTRAS EL SERVICIO ESTÉ ACTIVO", parent=v1)
            return  
        else:
            v1.destroy()
        
    v1.protocol("WM_DELETE_WINDOW", on_closing_monitoreo)
    
    v1.mainloop()

# ------------------------------------- DHCP ---------------------------------->

def dhcp():
    v3 = ctk.CTkToplevel()
    v3.title("CONFIGURAR SERVIDOR DHCP")
    v3.geometry("800x550+350+250")
    v3.attributes('-topmost', True)
    v3.grab_set()

    # Variables de los campos
    pool_ranges = ctk.StringVar()
    dhcp_name = ctk.StringVar()
    dhcp_interface = ctk.StringVar()
    dhcp_address = ctk.StringVar()
    dhcp_gateway = ctk.StringVar()
    dhcp_dns = ctk.StringVar()

    # --- Labels y Entradas ---
    ctk.CTkLabel(v3, text="Pool Ranges:", font=text_3).place(x=20, y=20)
    ctk.CTkEntry(v3, textvariable=pool_ranges, width=220).place(x=160, y=20)

    ctk.CTkLabel(v3, text="Nombre DHCP:", font=text_3).place(x=20, y=60)
    ctk.CTkEntry(v3, textvariable=dhcp_name, width=220).place(x=160, y=60)

    ctk.CTkLabel(v3, text="Interface:", font=text_3).place(x=20, y=100)
    listInterfaces = getInterfaces().split()
    cmb_interface = ctk.CTkComboBox(v3, variable=dhcp_interface, values=listInterfaces, width=220)
    cmb_interface.place(x=160, y=100)
    
    if listInterfaces:
        dhcp_interface.set(listInterfaces[0])

    ctk.CTkLabel(v3, text="Address (Red):", font=text_3).place(x=20, y=140)
    ctk.CTkEntry(v3, textvariable=dhcp_address, width=220,
                 placeholder_text="Ej: 192.168.56.0/24").place(x=160, y=140)

    ctk.CTkLabel(v3, text="Gateway:", font=text_3).place(x=20, y=180)
    ctk.CTkEntry(v3, textvariable=dhcp_gateway, width=220,
                 placeholder_text="Ej: 192.168.56.240").place(x=160, y=180)

    ctk.CTkLabel(v3, text="DNS Server:", font=text_3).place(x=20, y=220)
    ctk.CTkEntry(v3, textvariable=dhcp_dns, width=220,
                 placeholder_text="Ej: 8.8.8.8").place(x=160, y=220)

    # --- Combobox de servidores DHCP existentes ---
    ctk.CTkLabel(v3, text="Servidores DHCP existentes", font=text_3).place(x=525, y=110)
    existing_servers = ctk.StringVar()
    listDHCP = getDHCPServers().split()
    cmb_existentes = ctk.CTkComboBox(v3, variable=existing_servers, values=listDHCP, width=220)
    cmb_existentes.place(x=500, y=140)
    
    if listDHCP:
        existing_servers.set(listDHCP[0])
    else:
        existing_servers.set("")

    def refrescar_dhcp_combobox():
        nuevos = getDHCPServers().split()
        cmb_existentes.configure(values=nuevos)
        existing_servers.set(nuevos[0] if nuevos else "")

    # --- Guardar (ejecuta dhcp.sh con los parámetros) ---
    def save_DHCP():
        pr = str(pool_ranges.get()).strip()
        dn = str(dhcp_name.get()).strip()
        it = str(dhcp_interface.get()).strip()
        ad = str(dhcp_address.get()).strip()
        gw = str(dhcp_gateway.get()).strip()
        dn_srv = str(dhcp_dns.get()).strip()

        if not (pr and dn and it and ad and gw and dn_srv):
            messagebox.showwarning("AVISO", message="Debes completar todos los campos", parent=v3)
            return

        enc = '#!/bin/bash'
        cs = "'"

        com_pool = "ip pool add name=pool_"+dn+" ranges="
        com_server = 'ip dhcp-server add name='
        com_server2 = ' interface='
        com_server3 = ' address-pool=pool_'+dn+' disabled=no'
        com_network = 'ip dhcp-server network add address='
        com_network2 = ' gateway='
        com_network3 = ' dns-server='

        linea1 = (str(conexion) + '' + str(cs) + '' + str(com_pool) + '' + str(pr) + '' + str(cs))
        linea2 = (str(conexion) + '' + str(cs) + '' + str(com_server) + '' + str(dn)
                  + '' + str(com_server2) + '' + str(it) + '' + str(com_server3) + '' + str(cs))
        linea3 = (str(conexion) + '' + str(cs) + '' + str(com_network) + '' + str(ad)
                  + '' + str(com_network2) + '' + str(gw) + '' + str(com_network3) + '' + str(dn_srv) + '' + str(cs))

        os.system("sudo echo 1 > /home/"+linux_user+"/TEA/backend/dhcp.sh")
        os.system("sudo chmod -R 777 /home/"+linux_user+"/TEA/backend/dhcp.sh")

        pf = open("/home/"+linux_user+"/TEA/backend/dhcp.sh", "w")
        pf.write(enc)
        pf.write("\n")
        pf.write(linea1)
        pf.write("\n")
        pf.write(linea2)
        pf.write("\n")
        pf.write(linea3)
        pf.write("\n")
        pf.close()

        # Pausa estrategica
        time.sleep(0.2)

        os.system("echo %s|sudo -S %s" % (linux_password,"sudo /./home/"+linux_user+"/TEA/backend/dhcp.sh"))

        # Validar si se guardo el servidor
        servidores_actuales = getDHCPServers().split()

        if dn not in servidores_actuales:
            messagebox.showerror("ERROR", message="No se ha podido guardar el servidor. Revisar los datos y la conexión", parent=v3)
            return

        messagebox.showinfo("INFO", message="Servidor DHCP configurado exitosamente", parent=v3)

        pool_ranges.set('')
        dhcp_name.set('')
        dhcp_address.set('')
        dhcp_gateway.set('')
        dhcp_dns.set('')
        refrescar_dhcp_combobox()

    btn_guardar = ctk.CTkButton(v3, text="Crear Servidor DHCP", fg_color="black", text_color="green",
                                 font=text_3, command=save_DHCP)
    btn_guardar.place(x=130, y=270)

    def eliminar_dhcp():
        server_name = str(existing_servers.get())

        if not server_name:
            messagebox.showwarning("AVISO", message="No hay un servidor DHCP seleccionado", parent=v3)
            return

        confirmar = messagebox.askyesno("CONFIRMAR ELIMINACIÓN",
            message='¿Seguro que deseas eliminar el servidor DHCP "'+str(server_name)+'"?',
            parent=v3
        )

        if not confirmar:
            return

        success = os.system(str(conexion) + " '/ip dhcp-server remove [find name=" + server_name + "]'")

        servers_saved_dhcp = getDHCPServers().split()

        if server_name in servers_saved_dhcp or success == 1:
            messagebox.showwarning("ERROR", message="El servidor DHCP "+server_name+" no puedo eliminarse correctamente.", parent=v3)
            return
        
        messagebox.showinfo("INFO", message='Servidor DHCP eliminado', parent=v3)

        refrescar_dhcp_combobox()
    
    btn_eliminar = ctk.CTkButton(v3, text="ELIMINAR DHCP", fg_color="black", text_color="red",
                                   font=text_2, width=150, command=eliminar_dhcp)
    btn_eliminar.place(x=535, y=185)

    def consulta_pool():
        print("consulta pool ...")
        os.system("echo %s|sudo -S %s" % (linux_password,"sudo /./home/"+linux_user+"/TEA/backend/consulta_pool.sh "+ IP + ' ' + str(linux_user) +" > data/consulta_pool.txt"))
        valor=subprocess.check_output("cat /home/"+linux_user+"/TEA/data/consulta_pool.txt",shell=True)
        placeArea(v3, 80, 10, 12, 330, valor)

    def consulta_dhcp():
        print("consulta dhcp server ...")
        os.system("echo %s|sudo -S %s" % (linux_password,"sudo /./home/"+linux_user+"/TEA/backend/consulta_dhcp.sh "+ IP + ' ' + str(linux_user) +" > data/consulta_dhcp.txt"))
        valor=subprocess.check_output("cat /home/"+linux_user+"/TEA/data/consulta_dhcp.txt",shell=True)
        placeArea(v3, 80, 10, 12, 330, valor)

    def consulta_net():
        print("consulta dhcp network...")
        os.system("echo %s|sudo -S %s" % (linux_password,"sudo /./home/"+linux_user+"/TEA/backend/consulta_network.sh "+ IP + ' ' + str(linux_user) +" > data/consulta_network.txt"))
        valor=subprocess.check_output("cat /home/"+linux_user+"/TEA/data/consulta_network.txt",shell=True)
        placeArea(v3, 80, 10, 12, 330, valor)


    btn_consulta_pool=ctk.CTkButton(v3,text="Consulta Pool",fg_color="black",text_color="blue",command=consulta_pool)
    btn_consulta_pool.place(x=600,y=350)
    btn_consulta_dhcp=ctk.CTkButton(v3,text="Consulta DHCP",fg_color="black",text_color="blue",command=consulta_dhcp)
    btn_consulta_dhcp.place(x=600,y=390)
    btn_consulta_net=ctk.CTkButton(v3,text="Consulta Net",fg_color="black",text_color="blue",command=consulta_net)
    btn_consulta_net.place(x=600,y=430)
    
    v3.mainloop()   

# ------------------------------------- DNS ---------------------------------->

def dns():
    v4 = ctk.CTkToplevel()
    v4.title("CONFIGURAR SERVIDOR DNS")
    v4.geometry("530x420+550+300")
    v4.attributes('-topmost', True)
    v4.grab_set()

    # Variables de los campos
    dns_servers = ctk.StringVar()
    dns_allow_remote = ctk.StringVar(value="no")

    # --- Labels y Entradas ---
    ctk.CTkLabel(v4, text="Servidores DNS:", font=text_3).place(x=20, y=20)
    ctk.CTkEntry(v4, textvariable=dns_servers, width=250).place(x=170, y=20)

    ctk.CTkLabel(v4, text="Allow Remote Requests:", font=text_3).place(x=20, y=60)
    chk_remote = ctk.CTkCheckBox(v4, variable=dns_allow_remote, text="",
                                   onvalue="yes", offvalue="no")
    chk_remote.place(x=210, y=60)

    # --- Configurar DNS ---
    def guardar_dns():
        servers = str(dns_servers.get()).strip()
        remote = str(dns_allow_remote.get())

        if not servers:
            messagebox.showwarning("AVISO", message="Debes ingresar al menos un servidor DNS", parent=v4)
            return

        enc = '#!/bin/bash'
        cs = "'"
        com1 = "ip dns set servers="
        com2 = ' allow-remote-requests='

        cadena1 = (str(conexion) + '' + str(cs) + '' + str(com1) + '' + str(servers)
                   + '' + str(com2) + '' + str(remote) + '' + str(cs))

        os.system("sudo echo 1 > /home/"+linux_user+"/TEA/backend/configurar_dns.sh")
        os.system("sudo chmod -R 777 /home/"+linux_user+"/TEA/backend/configurar_dns.sh")

        pf = open("/home/"+linux_user+"/TEA/backend/configurar_dns.sh", "w")
        pf.write(enc)
        pf.write("\n")
        pf.write(cadena1)
        pf.write("\n")
        pf.close()

        # Pausa estrategica
        time.sleep(0.2)
         
        success = os.system("echo %s|sudo -S %s" % (linux_password,'sudo /./home/'+linux_user+'/TEA/backend/configurar_dns.sh'))

        dns_actual = getDNS()

        # Si no se guarda la configuración muestra un error
        if not (dns_actual == servers) or success == 1:
            messagebox.showinfo("INFO", message="Revisar la información ingresada, valores invalidos", parent=v4)    
            return

        messagebox.showinfo("INFO", message="Servidor DNS configurado exitosamente", parent=v4)
        dns_servers.set('')
        showDNS()

    btn_guardar_dns = ctk.CTkButton(v4, text="Configurar DNS", fg_color="black", text_color="green",
                                     font=text_3, command=guardar_dns)
    btn_guardar_dns.place(x=20, y=110)

    # --- Eliminar configuración DNS ---
    def eliminar_dns():
        confirmar = messagebox.askyesno(
            "CONFIRMAR ELIMINACIÓN",
            message="¿Seguro que deseas eliminar la configuración DNS actual?",
            parent=v4
        )

        if not confirmar:
            return

        enc = '#!/bin/bash'
        cs = "'"
        cadena1 = (str(conexion) + '' + str(cs) + 'ip dns set servers="" allow-remote-requests=no' + '' + str(cs))

        os.system("sudo echo 1 > /home/"+linux_user+"/TEA/backend/eliminar_dns.sh")
        os.system("sudo chmod -R 777 /home/"+linux_user+"/TEA/backend/eliminar_dns.sh")

        pf = open("/home/"+linux_user+"/TEA/backend/eliminar_dns.sh", "w")
        pf.write(enc)
        pf.write("\n")
        pf.write(cadena1)
        pf.write("\n")
        pf.close()

        # Pausa estrategica
        time.sleep(0.2)

        success = os.system("echo %s|sudo -S %s" % (linux_password,'sudo /./home/'+linux_user+'/TEA/backend/eliminar_dns.sh'))

        dns_actual = getDNS()

        if not (dns_actual == "") or success == 1:
            messagebox.showwarning("ERROR", message="No se ha podido borrar el DNS.", parent=v4)
            return
        
        messagebox.showinfo("INFO", message="Configuración DNS eliminada", parent=v4)
        showDNS()

    btn_eliminar_dns = ctk.CTkButton(v4, text="Eliminar DNS", fg_color="black", text_color="red",
                                      font=text_3, command=eliminar_dns)
    btn_eliminar_dns.place(x=180, y=110)

    # --- Consultar configuración DNS actual ---
    def showDNS():
        print("consulta dns ...")
        os.system(conexion+'"ip dns print" > data/informeDNS.txt')
        valor=subprocess.check_output("sudo cat /home/"+linux_user+"/TEA/data/informeDNS.txt",shell=True)
        placeArea(v4, 70, 12, 20, 170, valor)
    
    btn_show_dns = ctk.CTkButton(v4, text="Consultar DNS", fg_color="black", text_color="blue",
                                       font=text_3, command=showDNS)
    btn_show_dns.place(x=340, y=110)

    v4.mainloop()

# ------------------------------------- IP ROUTES ---------------------------------->

def ip_routes():
    v5 = ctk.CTkToplevel()
    v5.title("RUTAS ESTÁTICAS")
    v5.geometry("720x480+350+250")
    v5.attributes('-topmost', True)
    v5.grab_set()

    # Variables de los campos
    route_dst = ctk.StringVar()
    route_gateway = ctk.StringVar()
    route_comment = ctk.StringVar()

    # --- Labels y Entradas ---
    ctk.CTkLabel(v5, text="Address/Mask:", font=text_3).place(x=20, y=20)
    ctk.CTkEntry(v5, textvariable=route_dst, width=220,
                 placeholder_text="Ej: 192.168.10.0/24").place(x=160, y=20)
    
    ctk.CTkLabel(v5, text="Gateway:", font=text_3).place(x=20, y=60)
    ctk.CTkEntry(v5, textvariable=route_gateway, width=220,
                 placeholder_text="Ej: 192.168.56.1").place(x=160, y=60)

    ctk.CTkLabel(v5, text="Comment:", font=text_3).place(x=20, y=100)
    ctk.CTkEntry(v5, textvariable=route_comment, width=220,
                 placeholder_text="Ej: Ruta hacia red interna").place(x=160, y=100)

    # Función para refrescar el combobox de rutas
    def refrescar_routes_combobox():
        nuevas = getRoutes().split()
        cmb_routes.configure(values=nuevas)
        existing_routes.set(nuevas[0] if nuevas else "")
    
    # --- Crear ruta: genera el .sh dinámicamente y lo ejecuta ---
    def crear_ruta():
        dst = str(route_dst.get()).strip()
        gw = str(route_gateway.get()).strip()
        comm = str(route_comment.get()).strip()

        if not (dst and gw):
            messagebox.showwarning("AVISO", message="Dst-Address y Gateway son obligatorios", parent=v5)
            return

        enc = '#!/bin/bash'
        cs = "'"
        com1 = "ip route add dst-address="
        com2 = ' gateway='
        com3 = ' comment='

        cadena1 = (str(conexion) + '' + str(cs) + '' + str(com1) + '' + str(dst)
                   + '' + str(com2) + '' + str(gw) + '' + str(com3) + '"' + str(comm) + '"' + str(cs))

        os.system("sudo echo 1 > /home/"+linux_user+"/TEA/backend/route_add.sh")
        os.system("sudo chmod -R 777 /home/"+linux_user+"/TEA/backend/route_add.sh")

        pf = open("/home/"+linux_user+"/TEA/backend/route_add.sh", "w")
        pf.write(enc)
        pf.write("\n")
        pf.write(cadena1)
        pf.write("\n")
        pf.close()

        # Pausa estrategica
        time.sleep(0.2)

        success = os.system("echo %s|sudo -S %s" % (linux_password,'sudo /./home/'+linux_user+'/TEA/backend/route_add.sh'))

        if not (route_exists(dst)) or success == 1:
            messagebox.showwarning("ERROR",
                message="No se ha podido guardar la ruta correctamente. Revisa los datos ingresados.",
                parent=v5)
            return

        messagebox.showinfo("INFO", message="Ruta estática creada exitosamente", parent=v5)

        route_dst.set('')
        route_gateway.set('')
        route_comment.set('')
        refrescar_routes_combobox()
        showStaticRoute()

    btn_crear_ruta = ctk.CTkButton(v5, text="Crear Ruta", fg_color="black", text_color="green",
                                    font=text_3, command=crear_ruta)
    btn_crear_ruta.place(x=20, y=140)

    # --- Combobox de rutas existentes ---
    ctk.CTkLabel(v5, text="Rutas existentes:", font=text_3).place(x=480, y=20)
    existing_routes = ctk.StringVar()
    listRoutes = getRoutes().split()
    cmb_routes = ctk.CTkComboBox(v5, variable=existing_routes, values=listRoutes, width=260)
    cmb_routes.place(x=420, y=50)

    if listRoutes:
        existing_routes.set(listRoutes[0])
    else:
        existing_routes.set("")

    # --- Eliminar ruta ---
    def eliminar_ruta():
        dst_seleccionado = str(existing_routes.get()).strip()

        if not dst_seleccionado:
            messagebox.showwarning("AVISO", message="No hay una ruta seleccionada", parent=v5)
            return

        confirmar = messagebox.askyesno(
            "CONFIRMAR ELIMINACIÓN",
            message='¿Seguro que deseas eliminar la ruta hacia "'+dst_seleccionado+'"?',
            parent=v5
        )

        if not confirmar:
            return

        enc = '#!/bin/bash'
        cs = "'"
        com1 = "ip route remove [find dst-address="
        cadena1 = (str(conexion) + '' + str(cs) + '' + str(com1) + '' + str(dst_seleccionado.split('|')[0]) + ']' + '' + str(cs))
        
        os.system("sudo echo 1 > /home/"+linux_user+"/TEA/backend/route_remove.sh")
        os.system("sudo chmod -R 777 /home/"+linux_user+"/TEA/backend/route_remove.sh")

        pf = open("/home/"+linux_user+"/TEA/backend/route_remove.sh", "w")
        pf.write(enc)
        pf.write("\n")
        pf.write(cadena1)
        pf.write("\n")
        pf.close()

        # Pausa estrategica
        time.sleep(0.2)

        # Ejecutar el programa
        success = os.system("echo %s|sudo -S %s" % (linux_password,'sudo /./home/'+linux_user+'/TEA/backend/route_remove.sh'))

        # Verificar si se borró la ruta
        if not(route_exists(dst_seleccionado.split('|')[0]) == "true") and success == 1:
            messagebox.showwarning("ERROR", message="No se ha podido borrar la ruta estática.", parent=v5)

        messagebox.showinfo("INFO", message="Ruta estática eliminada", parent=v5)

        refrescar_routes_combobox()
        showStaticRoute()

    btn_eliminar_ruta = ctk.CTkButton(v5, text="ELIMINAR RUTA", fg_color="black", text_color="red",
                                       font=text_2, width=150, command=eliminar_ruta)
    btn_eliminar_ruta.place(x=450, y=90)

    # --- Consultar rutas ---
    def showStaticRoute():
        os.system(conexion + '"ip route print" > data/informeRoutes.txt')
        valor = subprocess.check_output("sudo cat /home/"+linux_user+"/TEA/data/informeRoutes.txt", shell=True)
        placeArea(v5, 90, 12, 20, 200, valor)

    btn_consultar_routes = ctk.CTkButton(v5, text="Consultar Rutas", fg_color="black", text_color="blue",
                                          font=text_3, command=showStaticRoute)
    btn_consultar_routes.place(x=280, y=140)

    v5.mainloop()

# ------------------------------------- RESPALDOS ---------------------------------->

def respaldos():
    v6 = ctk.CTkToplevel()
    v6.title("CREAR RESPALDOS")
    v6.geometry("650x300+450+350")
    v6.attributes('-topmost', True)
    v6.grab_set()

    def ver_respaldo():
        print("consulta respaldos ...")
        valor=subprocess.check_output("ls /home/"+linux_user+"/TEA/Backups",shell=True)
        placeArea(v6, 65, 10, 12, 20, valor)

    btn_ver_respaldo = ctk.CTkButton(v6, text="Ver Respaldos", fg_color="black", text_color="blue",
                                       command=ver_respaldo, font=text_3)
    btn_ver_respaldo.place(x=500, y= 80)

    def listar_respaldos():
        valor=subprocess.check_output("ls /home/"+linux_user+"/TEA/Backups",shell=True)
        return valor.decode('utf-8').split()

    ctk.CTkLabel(v6, text="Respaldos", font=text_3).place(x=12, y=230)
    list_respaldos = listar_respaldos()
    respaldo = ctk.StringVar()
    cmb_respaldos = ctk.CTkComboBox(v6, variable=respaldo, values=list_respaldos, width=250)
    cmb_respaldos.place(x=12, y=260)

    def refrescar_respaldo_combobox():
        nuevos = listar_respaldos()
        cmb_respaldos.configure(values=nuevos)
        respaldo.set(nuevos[0] if nuevos else "")

    def eliminar_respaldo():
        if cmb_respaldos.get() == "":
            messagebox.showinfo("INFO", message="No se ha seleccionado ningún respaldo", parent=v6)
            return
        
        # Validar selección
        validar = messagebox.askyesno("ELIMINAR RESPALDO",
                                      message="¿Está seguro de eliminar el respaldo "+str(cmb_respaldos.get())+"?", parent=v6)

        if validar:
            success = os.system("echo %s|sudo -S %s" % (linux_password,"sudo rm -r /home/"+linux_user+"/TEA/Backups/"+str(cmb_respaldos.get())))

            if success == 1:
                messagebox.showwarning("ERROR", message="No se ha podido eliminar el respaldo", parent=v6)
                return

            refrescar_respaldo_combobox()
            ver_respaldo()
            messagebox.showinfo("INFO", message="El respaldo ha sido eliminado", parent=v6)
                

    btn_eliminar_respaldo = ctk.CTkButton(v6, text="ELIMINAR RESPALDO", fg_color="black", text_color="red",
                                       command=eliminar_respaldo, font=text_2)
    btn_eliminar_respaldo.place(x=270, y=260)
    
    def crear_respaldo():
        print("creando respaldo...")

        confirmar = messagebox.askyesno("CONFIRMAR RESPALDO",
            message='¿Seguro que desea crear un respaldo?',
            parent=v6
        )

        if not confirmar:
            return

        success = os.system("echo %s|sudo -S %s" % (linux_password,"sudo /./home/"+linux_user+"/TEA/backend/respaldoMK.sh admin "+IP+" /home/"+linux_user+"/.ssh/mikrotik_tea_key"))

        if success == 1:
            messagebox.showwarning("ERROR", message="El respaldo no pudo guardarse correctamente")
            return

        ver_respaldo()
        refrescar_respaldo_combobox()

    btn_crear_respaldo = ctk.CTkButton(v6, text="Crear Respaldo", fg_color="black", text_color="green",
                                       command=crear_respaldo, font=text_3)
    btn_crear_respaldo.place(x=500, y=140)    

    v6.mainloop()



# Borde superior
border_sup = ctk.CTkFrame(v0, height=35, corner_radius=1, fg_color="#00B4D8").pack(side="top", fill="x")

# Zona de Etiquetas
label_t = ctk.CTkLabel(v0, text="CONTROL MIKROTIK ROUTER", font=text_1, fg_color="#00B4D8")
label_t.place(x=300, y=5)

label_name = ctk.CTkLabel(v0, text="Router Name: ", font=text_2)
label_name.place(x=100, y=100)

# Zona Cajas de Texto
global name
name = ctk.StringVar()
txt_name = ctk.CTkEntry(v0, textvariable=name, width=280)
txt_name.place(x=220, y=100)

# Zona de Botones
btn_save1 = ctk.CTkButton(v0, text="Save", fg_color="black", text_color="green",
                           command=setNameRouter, font=text_2)
btn_save1.place(x=285, y=140)

# IPv4 Router
global ipaddress, interface, comment
ipaddress = ctk.StringVar()
interface = ctk.StringVar()
comment = ctk.StringVar()

# Labels
label_ip = ctk.CTkLabel(v0, text="IP ADDRESS/MASK: ", font=text_3)
label_ip.place(x=550, y=220)

label_inter = ctk.CTkLabel(v0, text="INTERFACE: ", font=text_3)
label_inter.place(x=550, y=260)

label_comm = ctk.CTkLabel(v0, text="COMMENT: ", font=text_3)
label_comm.place(x=550, y=300)

# Cajas de Texto
txt_ip = ctk.CTkEntry(v0, textvariable=ipaddress, width=180)
txt_ip.place(x=680, y=220)

txt_comm = ctk.CTkEntry(v0, textvariable=comment, width=180)
txt_comm.place(x=680, y=300)

# Botones
btn_ip = ctk.CTkButton(v0, text="Save IP", text_color="green", fg_color="black",
                       command=save_IP, font=text_3)
btn_ip.place(x=630, y=345)

btn_name = ctk.CTkButton(v0, text="Consultar Router Name", fg_color="black", text_color="white",
                         command=read_routerName, font=text_3)
btn_name.place(x=550, y=420)

btn_ip_cons = ctk.CTkButton(v0, text="Consulta IP", fg_color="black", text_color="white",
                            command=read_ip, font=text_3)
btn_ip_cons.place(x=740, y=420)

btn_del = ctk.CTkButton(v0, text="DELETE", text_color="red", fg_color="black",
                         command=EvaluarCombo1, font=text_2)
btn_del.place(x=680, y=140)

btn_monitor = ctk.CTkButton(v0, text="Monitoreo", fg_color="black", text_color="white",
                            command=select_IP, font=text_3, width=160)
btn_monitor.place(x=550, y=470)

btn_dhcp = ctk.CTkButton(v0, text="Server DHCP", fg_color="black", text_color="white",
                         command=dhcp, font=text_3)
btn_dhcp.place(x=740, y=470)

btn_dns = ctk.CTkButton(v0, text="Servidor DNS", fg_color="black", text_color="white",
                         command=dns, font=text_3, width=160)
btn_dns.place(x=550, y=520)

btn_ip_routes = ctk.CTkButton(v0, text="IP Routes", fg_color="black", text_color="white",
                         command=ip_routes, font=text_3, width=140)
btn_ip_routes.place(x=740, y=520)

btn_backups = ctk.CTkButton(v0, text="Respaldos", fg_color="black", text_color="white",
                         command=respaldos, font=text_3, width=160)
btn_backups.place(x=20, y=520)

# Combobox
global combo1
combo1 = ctk.StringVar()
cmbDefaultValues = getInterfaces().split()
cmb1 = ctk.CTkComboBox(v0, variable=combo1, values=cmbDefaultValues, font=text_3, width=200)
cmb1.place(x=650, y=100)

cmbInterfacesAvailabes = getInterfacesAvailabes().split()
cmbInterfacesAvailabes.pop()
cmb_inter = ctk.CTkComboBox(v0, variable=interface, values= cmbInterfacesAvailabes, font=text_3, width=180)
cmb_inter.place(x=680, y=260)

# Cargar ventana predeterminada
# showAddress()

v0.mainloop()
