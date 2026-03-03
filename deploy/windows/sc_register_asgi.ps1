$serviceName = "AetherASGI"
$binPath = "python -m aether_core.deploy.asgi_run"
sc.exe create $serviceName binPath= "$binPath" start= auto
sc.exe description $serviceName "AETHER-X ASGI Shield"
sc.exe start $serviceName
