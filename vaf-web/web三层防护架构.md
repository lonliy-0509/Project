# 基于阿里云服务部署企业web三层防护架构

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-14-08-41-58-image.png)

一、环境准备

高可用：VAF主    8.217.253.126

                VAF从    47.86.229.64

web业务：    47.86.238.223

.

.

二、部署服务（vaf检测点web业务都需要安装）

1）安装docker

# step 1: 安装必要的一些系统工具

yum install -y yum-utils

# Step 2: 添加软件源信息

yum-config-manager --add-repo https://mirrors.aliyun.com/docker-ce/linux/centos/docker-ce.repo

# Step 3: 安装Docker

yum install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Step 4: 开启Docker服务

service status docker
systemctl enable docker

.

.

2）web服务器拉取nginx镜像

docker pull registry.cn-chengdu.aliyuncs.com/qiuyl01/nginx

.
docker run -dit --name nginx-web -p80:80 registry.cn-chengdu.aliyuncs.com/qiuyl01/nginx

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-14-08-56-08-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-14-08-56-14-image.png)

.

.

3）VAF节点安装部署

一键安装：3 分钟即可完成自动安装。

bash -c "$(curl -fsSLk https://waf-ce.chaitin.cn/release/latest/manager.sh)"

vaf脚本自动安装创建目录

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-14-08-59-13-image.png)

修改云服务安全组

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-14-09-05-40-image.png)

.

VAF主：

[INFO] Initial username：admin
[INFO] Initial password：mnpNJ8RM
[INFO] Done
[INFO  09:00:34]: 雷池 WAF 管理面板: https://172.21.92.13:9443/
[INFO  09:00:34]: 雷池 WAF 管理面板: https://0.0.0.0:9443/

8.217.253.126:9443

.

VAF从：

[INFO] Initial username：admin
[INFO] Initial password：iOSicvmn
[INFO] Done
[INFO  09:02:53]: 雷池 WAF 管理面板: https://172.21.92.14:9443/
[INFO  09:02:53]: 雷池 WAF 管理面板: https://0.0.0.0:9443/

47.86.229.64:9443

.

访问公网ip：9443

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-14-09-07-44-image.png)

.

配置云域名解析

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-14-09-22-28-image.png)

.

开通个人免费证书

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-14-09-23-03-image.png)

下载nginx证书

.

VAF主创建防护应用

1)先配置443证书

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-14-09-24-50-image.png)

2.配置应用域名（客户访问的域名，基于阿里云域名解析到vaf节点的域名）

监听端口80 443 需要手动配置证书

上有服务器（web业务）可以写ip也可以域名（需要vaf内置hosts解析到web业务，是虚拟的，不是公认dns）

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-14-13-14-55-image.png)

现在的雷池配置中，**上游服务器地址写的是 IP `http://47.86.238.223`**，这意味着：

1. 雷池 WAF 收到请求后，会直接把请求转发给这个 IP 地址。
2. 但web节点的 Nginx 配置里，`server_name` 通常是 `www.lijunfeng.xyz`，而不是 IP。
3. 当请求不带 `Host` 头或 `Host` 头是 IP 时，Nginx 会匹配到默认站点，导致配置的 `server_name` 站点不生效，从而出现跳转异常、502 等问题。

.

.

解决方案：把上游服务器改为域名（虚拟），再通过vaf容器里把改hosts解析到web节点

<img title="" src="file:///C:/Users/Lonliy/AppData/Roaming/marktext/images/2026-05-14-18-03-17-image.png" alt="" width="326">

需要手动配置容器hosts解析www.lijunfeng.xyz到web节点

不然会出现的问题如下：

<img src="file:///C:/Users/Lonliy/AppData/Roaming/marktext/images/2026-05-14-18-04-18-image.png" title="" alt="" width="537">

如果不加容器的 Hosts 解析，那么访问时会报 重定向太多 错误。

所以 WAF 反向代理直接配置域名，然后 WAF 服务的所有容器内，都通过本地域名解析，能避免造成循环跳转（也就是这里的 重定向太多 报错）。

.

先找到safelin/docker-compose.yaml

find / -name "docker-compose.yaml" 2>/dev/null | grep -i safeline

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-14-17-56-33-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-14-17-58-29-image.png)

extra_hosts:

    -  "www.lijunfeng.xyz:47.86.238.223"

.

.

测试防护效果

模拟 SQL 注入攻击: https://www.lijunfeng.xyz/?id=1+and+1=2+union+select+1

模拟 XSS 攻击: https://www.lijunfeng.xyz/?id=<img+src=x+onerror=alert()>

模拟路径穿越攻击: https://www.lijunfeng.xyz/?id=../../../../etc/passwd

模拟代码注入攻击: https://www.lijunfeng.xyz/?id=phpinfo();system('id')

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-14-18-56-35-image.png)

vaf面板查看

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-14-18-57-21-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-14-18-57-30-image.png)

.

.

cc防护-频率限制

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-14-18-58-59-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-14-19-03-02-image.png)

.

.

VAF高可用

1）访问waf2:9443

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-17-19-41-image.png)2）上传证书![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-17-22-43-image.png)

3）添加防护应用

<img src="file:///C:/Users/Lonliy/AppData/Roaming/marktext/images/2026-05-15-17-31-51-image.png" title="" alt="" width="406">

4）添加云解析到VAF从

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-17-30-03-image.png)

5）验证解析是否生效

yum install bind-utils -y

dig [www.lijunfeng.xyz](http://www.lijunfeng.xyz) @8.8.8.8

在谷歌dns中查这个域名**解析到哪个 IP**

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-17-54-17-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-17-49-08-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-17-52-40-image.png)

缺点：当用户访问域名时，waf节点的公网ip会直接暴露给客户。

解决方案：接入阿里云的负载均衡，用户访问域名解析到负载均衡的公网，原来的vaf节点ip不会爆露，大大提升安全性。

.

.

SLB负载均衡

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-19-28-04-image.png)

使用NLB负载均衡

1）创建实例，分配公网ip

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-19-28-42-image.png)

注意：创建的负载均衡的vpc必须和vaf节点同一个vpc，用户通过域名解析到负载均衡，负载均衡通过vip内网负载均衡vaf主从节点，是通过内网实现的。

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-19-30-33-image.png)

2）创建服务器组

<img src="file:///C:/Users/Lonliy/AppData/Roaming/marktext/images/2026-05-15-19-31-28-image.png" title="" alt="" width="274">

<img title="" src="file:///C:/Users/Lonliy/AppData/Roaming/marktext/images/2026-05-15-19-37-04-image.png" alt="" width="274">

调度算法一定要选源ip哈希，因为本质上我们的VAF节点依赖IP来做防护：例如ip黑白名单、CC攻击的频率限制、爬虫限制、IP地理封禁、登录次数失败统计。

- 源IP哈希保证同一客户端IP始终打到同一WAF节点，WAF的IP级计数、封禁、会话状态不会跨节点丢失，防护逻辑100%生效。
- 若用轮询/最小连接，同一IP的请求会打散到多WAF节点，导致频率限制失效、封禁不统一、误判率上升。

3）服务器组添加后端服务器

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-19-38-25-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-19-39-15-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-19-39-53-image.png)

4）配置NLB监听

80

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-19-41-44-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-19-42-01-image.png)

.

443

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-19-42-28-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-19-42-38-image.png)

5）配置域名解析

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-19-43-54-image.png)

复制DNS名称：

nlb-455yfysm9e7o3jo1ey.cn-hongkong.nlb.aliyuncsslbintl.com

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-19-44-29-image.png)

测试：dig www.lijunfeng.xyz

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-19-46-58-image.png)

住：43.99.48.157 | 47.83.22.166 均为负载均衡的公网ip，不再是vaf节点的ip。

.

.

tengine负载均衡（大多用于自建机房）

tengine1：47.86.237.57

tengine2：47.86.224.185

vaf1：172.21.92.13

vaf2：172.21.92.14

1）上传tengine包

mkdir /opt/{module,soft} 

module存放软件包，soft存放软件压缩包

mv tengine-2.4.1.tar.gz /opt/soft
cd /opt/soft && tar -xf tengine-2.4.1.tar.gz
mv /opt/soft/tengine-2.4.1 /opt/module/

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-20-13-37-image.png)

安装tengine的编译依赖环境

yum install -y gcc make pcre pcre-devel openssl-devel zlib zlib-devel

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-20-15-11-image.png)

.

cd /opt/module/tengine-2.4.1

./configure --prefix=/usr/local/tengine \
--with-http_ssl_module \
--with-http_v2_module \
--with-http_gzip_static_module \
--with-http_realip_module \
--with-http_stub_status_module \
--with-stream \
--with-stream_ssl_module \
--add-module=modules/ngx_http_upstream_check_module

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-20-15-57-image.png)

.

make && make install

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-20-18-19-image.png)

.

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-20-18-40-image.png)

.

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-20-20-20-image.png)

启动服务

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-20-20-36-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-20-20-53-image.png)

.

将tengine制作为系统服务启动，不用每次手动去目录下启动。

cat > /usr/lib/systemd/system/tengine.service <<EOF
[Unit]
Description=tengine - web server
After=network.target remote-fs.target nss-lookup.target

[Service]
Type=forking
PIDFile=/usr/local/tengine/logs/nginx.pid
ExecStartPre=/usr/local/tengine/sbin/nginx -t -c /usr/local/tengine/conf/nginx.conf
ExecStart=/usr/local/tengine/sbin/nginx -c /usr/local/tengine/conf/nginx.conf
ExecReload=/usr/local/tengine/sbin/nginx -s reload
ExecStop=/usr/local/tengine/sbin/nginx -s stop
PrivateTmp=true

[Install]
WantedBy=multi-user.target
EOF

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-20-22-54-image.png)

.

/usr/local/tengine/sbin/nginx -s stop
systemctl start tengine && systemctl enable tengine
systemctl status tengine

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-20-23-47-image.png)

.

由于是自编译，需要创建一个规范的目录

cd /usr/local/tengine/conf
mkdir -p {conf.d,sites-available,sites-enabled,modules-available,modules-enabled,snippets}

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-20-40-24-image.png)

.![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-21-41-04-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-22-01-51-image.png)

配置tengine主配置  nginx.conf

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-21-34-43-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-21-34-52-image.png)

住：sites-eanbled存放的是正在启用的占点目录：

这里的文件不是真实的文件，而是指向site-available的软连接。

用途：当我们想停掉某个网站，只需要删除软连接，而不需要删除available，当我们想再次启动网站就可以继续软连接。

sites-availabled存放的是可用的占点目录

.

进入到site-available可用站点目录创建并配置default.conf，最后软连接给site-enable ：

ln -s /usr/local/tengine/conf/sites-available/default.conf /usr/local/tengine/conf/sites-enabled/

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-21-47-52-3c2d0150099fa058e333e281ca7f6e4a.png)

配置default.conf

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-21-48-18-image.png)

浏览器访问tengine：47.86.237.57

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-21-51-35-image.png)

.

创建www.lijunfeng.xyz的占点配置文件

mkdir /usr/local/tengine/conf/cert

cert用来专门存放域名文件

cd /usr/local/tengine/conf/cert

mkdir www.lijunfeng.xyz（到时候占点配置需要引用这个目录）

cd www.lijunfeng.xyz 上传域名配置.pem | .key

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-21-58-57-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-21-59-12-image.png)

.

在/usr/local/tengine/conf/site-available/下创建www.lijunfeng.xyz.conf占点

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-22-07-38-image.png)

软连接到site-enable

ln -s /usr/local/tengine/conf/sites-available/www.lijunfeng.com.conf /usr/local/tengine/conf/sites-enabled/

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-22-13-59-image.png)

.

重启tengine

添加域名解析

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-22-48-47-image.png)

测试：dig www.lijunfeng.xyz

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-00-45-12-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-22-20-29-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-00-46-12-image.png)

可以看到这次访问的不是tengine403的画面了，是web业务的画面

.

.

查看tengine的日志

tail -f /usr/local/tengine/logs/access.log

在之前我把ip哈希改为了轮询，为了便于看到waf节点的内网ip

vaf1：172.21.92.13

vaf2：172.21.92.14

.

tengine1

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-15-22-26-31-image.png)

tengine2

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-00-44-53-image.png)

.

尝试把vaf1的容器停掉

进入到docker.compose.yaml配置目录

docker compose down

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-15-17-42-image.png)

再次访问域名，查看日志

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-15-16-20-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-15-16-31-image.png)

只负载到了vaf2节点vaf2：172.21.92.14

恢复vaf1日志就是轮询日志了

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-15-17-59-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-15-18-08-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-15-18-56-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-15-19-13-image.png)

.

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-01-48-58-image.png)

被动检查和主动检查

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-01-54-18-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-01-53-48-image.png)

.

当我们需要用到一些新的功能，以前的模块已经满足不了我们。

我们可以加入新的模块：静态加载模块 | 动态加载模块

静态加载模块：![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-15-39-12-image.png)

把自带的核心模块--with...加上，并且添加新的模块。一同编译到tengine的二进制文件里（新的）替换旧的文件

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-15-49-07-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-15-50-10-image.png)

只编译，不安装。否则会替换原始的配置和二进制文件

.

.

动态加载模块

1）先验证Tengine的Lua模块是否支持使用

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-15-58-57-image.png)

2）修改default.conf配置，添加lua验证接口。

location /lua {
 default_type 'text/plain';
 content_by_lua_file /usr/local/tengine/conf/lua/test.lua;
 }

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-00-55-image.png)

3）验证配置是否存在问题

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-02-27-image.png)

报错看，目前不支持引入lua模块

.

.

将lua脚本模块通过动态模块加载

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-06-19-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-06-29-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-08-17-image.png)

执行报错，显示需要为lua模块的代码安装依赖

1)安装Lua模块代码的依赖包

apt update
apt install -y luajit libluajit-5.1-dev # 或者 yum install -y luajit luajit-devel

.

在运行 ./configure 之前，先导出 LUAJIT_LIB 和 LUAJIT_INC 变量。

1）设置 LuaJIT 库路径

export LUAJIT_LIB=/usr/lib/x86_64-linux-gnu

2）设置 LuaJIT 头文件路径 (apt安装的头文件通常在 /usr/include/luajit-2.1 或 2.0)

.

先检查一下具体目录名

if [ -d "/usr/include/luajit-2.1" ]; then
    export LUAJIT_INC=/usr/include/luajit-2.1
else
    export LUAJIT_INC=/usr/include/luajit-2.0
fi

再次执行

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-16-56-image.png)

编译好的模块放在boject/目录下

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-19-46-image.png)

.

1）规范动态加载模块的方式

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-19-59-image.png)

2）修改nginx.conf的主配置文件

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-21-00-image.png)

include modules-enabled/*.conf;（支持通配符）

load_module /usr/local/tengine/conf/modules-enabled/ngx_http_lua_module.so;（不支持通配符）

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-21-54-image.png)

3）将模块.so拷贝到modules的目录下

cd /usr/local/tengine/conf

mkdir modules

cd /opt/module/tengine-2.4.1/objs/

cp objs/ngx_http_lua_module.so /usr/local/tengine/conf/modules

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-27-13-image.png)

.

创建50--ngx_http_lua_module.conf文件

文字命名规范：优先级排序数字-模块名.conf

cat > modules-available/50-ngx_http_lua_module.conf <<EOF
load_module conf/modules/ngx_http_lua_module.so;
EOF

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-30-58-image.png)

建立软连接

ln -s /usr/local/tengine/conf/modules-available/50-ngx_http_lua_module.conf /usr/local/tengine/conf/modules-enabled/

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-31-50-image.png)

.

重新加载报错，因为这使用的是之前编译的二进制文件，现在不兼容动态模块加载，需要将新编译的程序替换掉现在的程序。

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-35-17-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-35-29-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-38-58-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-39-27-image.png)

访问ip/lua

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-40-23-image.png)

.

总结  配置nginx.conf是引入modules-enable文件

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-47-01-image.png)

modules-enalbe目录里编写了conf配置里面加载了conf/modules里的模块

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-49-33-image.png)

conf目录下的modules目录里存放了所有动态模块\*.so

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-52-23-image.png)

conf目录下创建了lua目录，里面存放了很多lua脚本

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-48-13-image.png)

default.conf里调用lua目录里的脚本

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-47-52-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-16-54-20-image.png)

.

.

下次需要添加新模块时：

在通过编译后，需要将.so文件引入到/usr/local/tengine/modules/

同时还需要将主程序二进制文件替换

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-17-01-50-image.png)

.

.

接入Cloudflare CDN

1）登录Cloudflare添加域名lijunfeng.xyz

2）选择免费套餐

3）点击记录分配两个NS地址![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-22-34-11-image.png)

4）登录阿里云修改NFS服务器，把默认阿里云DNS改成Cloudflare名称服务器

5）等待系统验证

6）进入DNS页面添加解析记录

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-16-22-35-32-image.png)

注：两个ip对应tengine的负载均衡

7）配置ssl证书

至此！项目完成

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-14-08-41-58-image.png)


