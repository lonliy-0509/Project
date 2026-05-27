基于 Jenkins+Harbor 的 CI/CD 自动化发布系统

# 第一阶段：环境准备与基础服务器配置

一：准备工作

Jenkins 主节点：47.86.224.185

Harbor 镜像仓库：47.86.237.57

生产 / 测试服务器：47.86.238.223

.

二、每台服务区安装部署docker

1）添加docker源

yum-config-manager --add-repo https://mirrors.aliyun.com/docker-ce/linux/centos/docker-ce.repo

2）安装docker-ce docker compose 

yum install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

3）开启docker服务

systemctl start docker

systemctl enabl docker

.

三、配置docker的镜像加速（阿里云）

1）登录阿里云搜索容器镜像服务

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-15-51-46-image.png)

2）复制加速器地址

https://bhsgcxt8.mirror.aliyuncs.com

3）创建docker配置目录

mkdir -p /etc/docker

vim /etc/docker/daemon.json

提前配置Harbor的非安全访问，让 Docker 信任你的 HTTP Harbor 地址

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-18-02-30-image.png)

{
 "registry-mirrors": ["https://bhsgcxt8.mirror.aliyuncs.com"],
 "insecure-registries": ["47.86.237.57:80"]
}

4）重启Docker并设置开机启动

 systemctl daemon-reload
systemctl restart docker 

systemctl enable docker

.

四、在jenkins服务器上生成ssh密钥推送到生产服务器

原因：jenkins需要通过ssh远程连接生产服务器执行部署脚本。

1）ssh-keygen（一路回车）

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-16-15-20-image.png)

2）ssh-copy-id 47.86.238.223

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-16-15-51-image.png)

3）ssh 47.86.238.223

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-16-16-30-image.png)

.

.

.

# 第二阶段：Harbor 私有镜像仓库与           搭建与基础配置

一、下载Harbor离线安装包

1）指定安装到/usr/local目录

cd /usr/local

2）下载安装包

wget https://github.com/goharbor/harbor/releases/download/v2.10.2/harbor-offline-installer-v2.10.2.tgz

3）解压安装包

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-16-26-17-image.png)

二、修改Harbor的核心配置文件

1）复制模板文件为正式配置文件 cp harbor.yml.tmpl harbor.yml

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-16-30-09-image.png)

2）编辑harbor.yml

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-16-36-06-image.png)

三、启动Harbor服务

1）执行安装脚本

./install.sh

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-17-37-40-image.png)

2）浏览器访问47.86.237.57

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-17-41-52-image.png)

四、Harbor的基础配置

1）新建项目

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-17-42-37-image.png)

2）创建ci/cd的专门用户,为了安全，我们不使用 admin 用户进行镜像推送，而是创建一个专用用户。

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-17-44-44-image.png)

3）给用户添加项目权限

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-17-45-29-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-17-45-33-image.png)

五、测试本地镜像推送到Harbor

1）docker登录Harbor，这里对应了之前docker的配置，为了信任ip+端口登录

Docker 默认认为所有镜像仓库都是 HTTPS 加密的。但你的 Harbor 没有配置 HTTPS 证书，只能通过 HTTP 访问，所以必须在客户端配置 `insecure-registries`，让 Docker 信任这个非加密的仓库地址。

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-18-02-44-image.png)

docker login 47.86.237.57 -u lijunfeng -p Aa@123ljf

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-18-03-46-image.png)

这里发现报错了，默认转到443端口，需要指定http协议。

docker login http://47.86.237.57:80 -u lijunfeng -p Aa@123ljf

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-18-04-47-image.png)

2）先拉取一个alpine镜像

docker pull nginx:alpine

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-18-06-18-image.png)

3）给镜像打标签之前先了解docker推送镜像名的格式

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-18-16-49-image.png)

docker tag nginx:alpine 47.86.237.57:80/cicd-project/nginx-test:v1.0

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-18-13-16-image.png)

4）推送镜像到Harbor

docker push 7.86.237.57:80/cicd-project/nginx-test:v1.0

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-18-14-27-image.png)

5）浏览器查看harbor的项目

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-18-17-37-image.png)

6）测试从Harbor拉取镜像

    先删除本地的镜像

docker rmi 镜像名:版本

docker pull 47.86.237.57:80/cicd-project/nginx-test:v1.0

需要默认指定端口，不然docker拉取镜像仓库默认都是走的https，但是我们没有配置。

    从Harbor拉取镜像

docker pull 47.86.237.57:80/cicd-project/nginx-test:v1.0

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-18-41-22-image.png)

六、配置所有服务器都能访问到Harbor并能拉取镜像

1）编辑Docker配置

vim /etc/docker/daemon.json

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-18-02-30-image.png)

systemctl daemon-reload
systemctl restart docker

2）验证所有服务器都能登录Harbor

docker login 47.86.237.57:80 -u lijunfeng -p Aa@123ljf

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-18-50-28-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-18-50-36-image.png)

.

.

.

# 第三阶段：Jenkins主节点搭建与基础配置

一、使用Docker部署jenkins服务

1）创建Jenkins数据挂载目录（用于持久化数据，容器删除后数据不会丢失） 

mkdir -p /data/jenkins_home

2）赋予目录最高权限（解决Jenkins容器内权限不足问题） 

chmod 777 /data/jenkins_home

3）拉取Jenkins镜像并启动容器

docker run -d \
 --name jenkins \
 --restart=always \
 -p 8080:8080 \
 -p 50000:50000 \
 -v /data/jenkins_home:/var/jenkins_home \
 -v /var/run/docker.sock:/var/run/docker.sock \
 -v /usr/bin/docker:/usr/bin/docker \
 -v /usr/local/bin/docker-compose:/usr/local/bin/docker-compose \
 jenkins/jenkins:2.440.3-lts

参数解释：

- `-d`：后台运行容器
- `--name jenkins`：给容器命名为 jenkins
- `--restart=always`：容器随 Docker 服务自动启动
- `-p 8080:8080`：映射 Jenkins Web 界面端口
- `-p 50000:50000`：映射 Jenkins 代理节点通信端口
- `-v /data/jenkins_home:/var/jenkins_home`：持久化 Jenkins 数据
- `-v /var/run/docker.sock:/var/run/docker.sock`：把宿主机的 Docker 守护进程挂载到容器里，让 Jenkins 能直接操作宿主机的 Docker，比如 `docker build`、`docker push`，不用在容器里再装一遍 Docker。
- `-v /usr/bin/docker:/usr/bin/docker`：把宿主机的 `docker` 命令挂载到容器里，Jenkins 流水线里直接写 `docker build` 就能调用宿主机的命令。
- `-v /usr/local/bin/docker-compose:/usr/local/bin/docker-compose`：同理，挂载 `docker-compose` 命令，让 Jenkins 能执行 `docker-compose up` 之类的编排操作。
- `jenkins/jenkins:2.440.3-lts`：使用长期支持版 Jenkins 镜像

4）查看容器启动日志，docker logs -f （实时跟踪）容器名

docker logs -f jenkins

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-20-17-12-image.png)

复制初始密码

7f5b521195834bd0a7b69e9ed25fc37a

二、Jenkins初始化配置

1）浏览器访问47.86.224.185:8080

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-20-21-08-image.png)

2）自定义安装插件，把本地插件移动到服务器里/data/jenkins_home/plugins/

因为一开始创建容器就把/data/jenkins_home挂载到容器的/var/jenkins_home里

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-20-26-50-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-20-27-03-image.png)

解压

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-20-27-49-image.png)

重启容器

docker restart jenkins

3）浏览器重新访问47.86.224.185:8080

4）创建用户

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-20-33-58-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-20-34-34-image.png)

此项目需要用到的插件

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-20-35-35-image.png)

在之前我们已经自定义安装了

四、Jenkins全局工具配置

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-20-38-32-image.png)

1）配置JDK（给项目编译的时候用）

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-20-43-53-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-20-44-12-image.png)

2）配置Maven

- 找到 "Maven" 部分，点击 "新增 Maven"
- Maven 名称：`maven3.9`
- 勾选 "自动安装"
- 版本：选择最新的 3.9.x 版本（如 3.9.6）

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-20-46-00-image.png)

3）配置git

- 找到 "Git" 部分，点击 "新增 Git"
- Git 名称：`git`
- 取消勾选 "自动安装"
- Path to Git executable：`/usr/bin/git`（Jenkins 容器内默认的 Git 路径）

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-20-47-19-image.png)

五、配置Jenkins的凭证

- 访问 Harbor 镜像仓库的用户名密码凭证
- 远程访问生产服务器的 SSH 凭证

1）配置Harbor访问凭证![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-20-59-26-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-21-02-52-image.png)

- 类型：选择 "用户名与密码"
- 用户名：`lijunfeng`（我们在 Harbor 中创建的专用用户）
- 密码：`Aa@123ljf`（你设置的 Harbor 用户密码）
- ID：`harbor`（**非常重要**，后面流水线会用到这个 ID）
- 描述：`Harbor镜像仓库访问凭证`
- 点击 "创建"

2）配置生产服务器ssh

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-13-52-12-image.png)

- 再次点击 "添加凭据"

- 类型：选择 "SSH Username with private key"

- 用户名：`root`（生产服务器的登录用户）

- Private Key：选择 "Enter directly"

- 点击 "添加"，粘贴**Jenkins 服务器上生成的私钥内容**
  
  > 私钥获取方法：在 jenkins-master 服务器上执行`cat /root/.ssh/id_rsa`，复制全部内容（包括 -----BEGIN RSA PRIVATE KEY----- 和 -----END RSA PRIVATE KEY-----）

- ID：`server-ssh`（**非常重要**，后面流水线会用到这个 ID）

- 描述：`生产服务器SSH访问凭证`

- 点击 "创建"

一开始就把公钥给到业务服务器了，这一步就相当于把钥匙交给 Jenkins，让它去开业务服务器的门。

六、验证jenkins的Docker和Harbor的权限

1）登录Harbor

docker login http://47.86.237.57:80 -u lijunfeng -p Aa@123ljf

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-21-24-02-image.png)

由于容器里的docker默认走了https通道，但是我们没有权限去改/etc/docker

所以我们要删掉容器，重新创建一个容器并把宿主机的/etc/docker 挂载到容器的/etc/docker

2）先删除容器

docker rm -f `docker ps -qa`

3）再创建容器（在末尾加一条挂载参数）

docker run -d \
--name jenkins \
--restart=always \
-p 8080:8080 \
-p 50000:50000 \
-u root \
-v /data/jenkins_home:/var/jenkins_home \
-v /var/run/docker.sock:/var/run/docker.sock \
-v /usr/bin/docker:/usr/bin/docker \
-v /usr/local/bin/docker-compose:/usr/local/bin/docker-compose \
-v /etc/docker:/etc/docker \
jenkins/jenkins:2.440.3-lts

4）再次登录Harbor

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-21-30-39-image.png)

.

.

.

# 第四阶段：第一个完整Jenkins流水线实战

一、准备工作：一台本地服务器，创建示例项目

1）github上创建一个名为springboot-demo的项目

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-22-27-27-image.png)

2）github配置ssh，前提要本地服务器生成公钥

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-23-05-47-image.png)

3）将项目克隆到本地服务器

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-22-43-52-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-13-59-39-image.png)

4）创建Spring Boot项目架构

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-22-46-19-image.png)

5）编写完src和pom.xml后提交到github仓库

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-23-08-17-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-17-23-08-44-image.png)

6）查看github仓库

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-13-04-50-image.png)

二、编写Dockerfile（应用容器化）

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-13-06-50-image.png)

使用多阶段构建可以大大减小最终镜像的体积，构建阶段的 Maven 和源代码不会出现在最终镜像中。

住：编译代码需要用到jdk开发工具
        运行jar包需要用到jre运行环境
        jsk和jre的版本都要同一个版本

三、编写Jenkinsfile（流水线定义）

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-23-15-16-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-13-09-18-image.png)

注：阶段3怎么生成Harbor凭证的pipline语法

自定义用户名变量 HARBOR_USER

自定义密码变量 HARBOR_PASS

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-14-19-46-image.png)

下面生成的脚本代码写进Jenkinsfile，引用用户名和密码变量

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-14-21-11-image.png)

提交Dockerfile和Jenkinsfile

    git add Dockerfile Jenkinsfile

    git commit -m "Add Dockerfile and Jenkinsfile" 

    git push origin main

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-13-18-19-image.png)

四、在Jenkins中创建流水线任务

1）创建流水线任务

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-13-37-44-image.png)

2）配置流水线

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-14-01-04-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-14-00-45-image.png)

3）任务构建

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-14-03-58-image.png)

4）登录Harbor网页查看是否推送成功

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-14-04-52-image.png)

5）再次构建，查看Harbor仓库的容器tag版本

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-19-40-54-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-19-41-13-image.png)

Jenkins配置轮询SCM，在日程表每分钟定时检查github代码更新。

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-20-11-38-image.png)

保存后，Jenkins 会按照你设置的周期，自动去 GitHub 拉取代码，有更新就会触发流水线构建，完全不用依赖 GitHub 的 Webhook 推送了。

测试自动触发：

在本地服务器修改DemoApplication.java中的返回信息 

sed -i 's/Hello, Jenkins+Harbor CI\/CD!/Hello, Auto Trigger CI\/CD!/' src/main/java/com/example/demo/DemoApplication.java

 提交并推送 git add

git commit -m "Test auto trigger" 

git push origin main

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-20-09-22-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-20-13-05-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-20-13-14-image.png)

.

.

.

# 第五阶段：自动化部署与版本回滚实现

一、生产服务器部署环境准备

所有操作在prod-server：47.86.238.223上执行

1）验证Docker服务是否正常运行

docker version

2）验证是否能正常登录Harbor仓库

docker login 47.86.237.57:80 -u lijunfeng -p Aa@123ljf

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-20-58-48-image.png)

由于docker没有信任这个未加密的仓库地址，需要手动配置docker配置信任

3）修改配置docker vim /etc/docker/daemon.json

systemctl daemon-reload
systemctl restart docker

4）测试登录Harbor仓库

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-21-02-06-image.png)

5）创建部署的目录结构

创建应用部署根目录 mkdir -p /opt/apps/springboot-demo 

 创建日志目录 mkdir -p /opt/apps/springboot-demo/logs 

 创建脚本目录 mkdir -p /opt/apps/springboot-demo/scripts

6）编写docker-compose.yml文件

使用 Docker Compose 管理应用容器，比纯 docker run 命令更规范、更易维护

进入应用目录 

    cd /opt/apps/springboot-demo 

创建docker-compose.yml文件 

    vim docker-compose.yml

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-21-45-41-image.png)

二、编写核心部署脚本

在此之前先熟悉各个公钥密钥(本地指的是开发服务器)

起源：本地服务器要想拉取github仓库代码，生成密钥对，公钥放到github，私钥自己留着。

第一套密钥凭证：jenkins容器要拉取github的仓库代码，要存放本地服务器的密钥。

jenkins服务器想要连接生产服务器，生成密钥对，公钥放到生产服务器上。

第二套密钥凭证：jenkins容器要把镜像推到生产服务器，要存放jenkins服务器的密钥。

总结：从始至终，jenkins容器存放的永远是密钥。

.

现在是要在jenkins拉取github项目制作镜像推送到Harbor，再连接web业务服务器拉取Harbor镜像

    新增生产服务器凭证

这里为jenkins的密钥，公钥放到生产服务器上

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-22-42-06-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-22-43-21-image.png)

.

1）编写一个通用脚本，支持部署指定版本和回滚到任意历史版本

进入脚本目录

cd /opt/apps/springboot-demo/scripts

创建部署脚本

vim deploy.sh

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-22-46-55-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-22-47-06-image.png)2）给脚本赋予执行权限

chmod +x deploy.sh

3）手动测试部署脚本

部署我们之前构建的版本1

 ./deploy.sh 1

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-22-01-54-image.png)

4）测试访问web服务器

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-18-22-47-47-image.png)

三、扩展Jenkins流水线，添加自动部署阶段。

1）修改本地项目根目录的Jenkinsfile

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-00-35-22-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-00-35-34-image.png)

解释下第五步：

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-00-47-21-image.png)

2）提交并推送修改后的Jenkinsfile

git add Jenkinsfile 

git commit -m "Add auto deploy stage"

 git push origin main

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-00-02-30-image.png)

四、测试完整自动化流程

1）修改应用代码

修改返回信息 

sed -i 's#Hello, Auto Trigger CI/CD!#Hello, Full CI/CD Pipeline#' src/main/java/com/example/demo/DemoApplication.java

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-00-41-51-image.png)

提交并推送

 git add . 

git commit -m "Test full CI/CD pipeline" 

git push origin main

2）验证结果

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-00-43-12-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-00-43-58-image.png)

这个Jenkinsfile不支持回滚，因为构建的版本取决于构建号，生产环境的容器也取决于构建号。

五、实现版本回滚功能

1）配置 Jenkins 参数化构建

- 进入 Jenkins 任务配置页面
- 找到 "通用" 部分
- 勾选 "参数化构建过程"
- 点击 "添加参数" → 选择 "字符串参数"

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-19-43-41-50b5a72da18b94730ff6d15fa491cf34.png)

默认值为空

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-19-43-58-5819dd9e5b605aab54692aee5bc41dc7.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-19-43-22-62b1c9b99241b3a039b32e7a21475a7e.jpg)

2）修改Jenkinsfile，支持回滚

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-19-44-02-50a5f616f8d821886b8c2edf58cfeaaa.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-19-44-06-351f755df99da3111e729c67e45126a0.jpg)

住：IMAGE_TAG = "${params.ROLLBACK_VERSION == '' ? BUILD_NUMBER : params.ROLLBACK_VERSION}"

条件 ? 满足时用这个 : 不满足时用这个

3）提交并推送修改后的 Jenkinsfile

git add Jenkinsfile 

git commit -m "Add rollback support" 

git push origin main

4）查看当前版本及web页面

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-19-46-46-0c89f96c168bd4f8df85996a28b15865.png)

目前是版本7

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-19-46-51-cf5e343b8c0ed4a2aa2cd30597e09bd5.jpg)

5）测试版本回滚
        进入 Jenkins 任务页面
        点击左侧菜单栏的 "Build with Parameters"
        在 "ROLLBACK_VERSION" 输入框中输入一个历史版本号（比如1）
        点击 "构建"
        等待流水线执行完成
        访问[http://http://47.86.238.223/](http://http://47.86.238.223/)         ，你会看到应用已经回滚到了版本 1 的内容

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-19-46-56-0419d4443bdfa22f19802aab879eb1f4.jpg)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-19-47-23-d63307e4d8fea6cabfaa9977245579c3.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-19-47-28-c9d064fdca185a47e7a65be5df78411d.jpg)

.

.

.

# 基于CI-CD项目添加监控和告警

# 集成 Prometheus+Grafana

# 监控应用和流水线状态

# 第一阶段：Prometheus 核心服务搭建与服务器基础监控

一、监控系统整体架构与规划（全局观）

- **服务器基础监控**：3 台服务器的 CPU、内存、磁盘、网络、负载等系统指标
- **Docker 容器监控**：所有服务器上的容器运行状态、资源占用
- **Jenkins 监控**：流水线构建状态、构建时长、任务成功率、节点负载
- **应用监控**：Spring Boot 应用的 JVM 状态、接口 QPS、响应时间、错误率
- **Harbor 监控**：镜像仓库存储用量、镜像数量、拉取 / 推送统计

被监控端暴露指标 → Prometheus定时抓取并存储数据 → Grafana可视化展示 → Alertmanager发送告警通知

指标暴漏：它们会把自己 / 所在服务器的运行数据，转换成 Prometheus 能识别的格式，通过一个 HTTP 接口（通常是 `/metrics` 路径）暴露出来。

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-20-44-02-image.png)

二、Prometheus核心服务搭建

所有操作先在 Jenkins 服务器（47.86.224.185）执行

1）创建监控根目录

mkdir -p /opt/monitor/{prometheus,grafana,alertmanager} 

创建Prometheus配置目录和数据目录

mkdir -p /opt/monitor/prometheus/{config,data}    

给数据目录赋予权限（Prometheus容器内用户是nobody，必须给权限） 

chmod 777 /opt/monitor/prometheus/data

- Prometheus 要把监控数据存在这里
- 容器里的用户是 `nobody`
- 宿主机目录默认不让 `nobody` 写
- **不给权限 → 无法存数据 → 直接崩溃**

2）编写Prometheus核心配置文件

进入Prometheus配置目录 

cd /opt/monitor/prometheus/config

创建主配置文件 

vim prometheus.yml

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-21-53-43-image.png)

3）编写 Docker Compose 部署文件

进入监控根目录 

cd /opt/monitor 

创建docker-compose.yml 

vim docker-compose.yml

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-22-28-52-image.png)

4）启动Prometheus服务

启动Prometheus

docker compose up -d prometheus

查看容器状态

docker ps | grep prometheus

查看启动日志，确认没有报错

docker logs -f prometheus

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-21-55-01-image.png)

5）浏览器验证Prometheus

47.86.224.185:9090

提前在安全组放行9090端口

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-22-05-24-image.png)

三、在所有3台服务器上部署Node Export

Node Exporter 是 Prometheus 官方的服务器指标采集器，**必须在 Jenkins、Harbor、生产应用 3 台服务器上都安装**。

1）用docker部署

 启动Node Exporter容器

docker run -d \
 --name node_exporter \
 --restart=always \
 --net="host" \
 --pid="host" \
 -v "/:/host:ro,rslave" \
 prom/node-exporter:v1.8.1 \
 --path.rootfs=/host \
 --web.listen-address=:9100

2）验证Node Export 是否正常

查看容器状态 

docker ps | grep node_exporter 

测试指标接口是否正常 

curl http://localhost:9100/metrics

如果能返回一大串指标数据，说明 Node Exporter 部署成功。

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-22-13-14-image.png)

四、验证 Prometheus 数据抓取

1）开启安全组9100

2）点击顶部菜单栏的 `Status` → `Targets`

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-22-21-56-image.png)

.

.

.

# 第二阶段：Grafana 可视化平台搭建与服务器监控大盘

一、部署 Grafana 服务

1）进入监控根目录 

cd /opt/monitor

创建Grafana数据目录 

mkdir -p grafana/data 

【关键】设置目录权限，Grafana容器内用户ID为472，必须赋予权限否则启动失败 

chown -R 472:472 grafana/data

**核心原因就是「容器挂载宿主机目录时，宿主机的目录权限会限制容器内进程的读写操作」**。

chown改目录所属者

chmod改目录权限

2）修改Docker compose配置，添加Grafana服务

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-23-10-49-image.png)

只启动Grafana，不重启正在运行的Prometheus 

docker compose up -d grafana 

查看容器运行状态 

docker ps | grep grafana

查看启动日志，确认无报错 

docker logs -f grafana

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-23-14-17-image.png)

3）安全组放行3000端口（Grafana）

4）浏览器访问garfana  47.86.224.185:3000

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-23-16-07-image.png)

二、配置Prometheus数据源

这一步是让 Grafana 能从 Prometheus 中读取监控数据

1）进入数据源配置页面

1. 点击左侧菜单栏的 **Connections**（连接图标）
2. 点击 **Data sources**（数据源）
3. 点击右上角的 **Add data source**（添加数据源）
4. 在列表中找到并选择 **Prometheus**

2）配置 Prometheus 连接参数（只需要改2个核心参数）

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-23-20-16-image.png)

拉到最底部点击save&test，提示数据源连接成功

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-23-20-43-image.png)

三、导入服务器监控大盘

# 每个开源监控看板，都有**唯一数字 ID**

1.1进入导入大盘页面

1. 点击左侧菜单栏的 **Dashboards**（仪表盘图标）
2. 点击右上角的 **New** → 选择 **Import**（导入）

1.2 导入官方大盘

1. 在 **Import via [grafana.com](https://grafana.com)** 输入框中输入大盘 ID：`8919`
2. 点击右侧的 **Load**（加载）

1.3 配置大盘参数

1. **Name**：`服务器节点监控大盘`（可以自定义）
2. **Folder**：选择`General`（默认即可，也可以新建文件夹分类）
3. **Prometheus**：下拉选择我们刚才创建的`Prometheus`数据源
4. 点击 **Import**（导入）

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-19-23-22-42-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-18-04-02-image.png)

.

.

.

# 第三阶段：核心业务监控（Jenkins + 应用 + Harbor + 容器）

一、Prometheus配置热加载说明

后续我们会多次修改 Prometheus 配置，**不需要重启容器**，我们之前已经开启了热加载功能，每次修改完配置后执行以下命令即可生效：

curl -X POST http://localhost:9090/-/reload

二、模块1：Docker容器全量监控（cAdvisor）

cAdvisor 是 Google 官方的容器指标采集器，**需要在 Jenkins、Harbor、生产应用 3 台服务器上都部署**，监控所有 Docker 容器的运行状态。

1）3台服务器执行以下命令：

docker run -d \
 --name=cadvisor \
 --restart=always \
 --volume=/:/rootfs:ro \
 --volume=/var/run:/var/run:ro \
 --volume=/sys:/sys:ro \
 --volume=/var/lib/docker/:/var/lib/docker:ro \
 --volume=/dev/disk/:/dev/disk:ro \
 --publish=8081:8080 \
 --privileged=true \
 --device=/dev/kmsg \
 gcr.io/cadvisor/cadvisor:v0.49.1

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-18-12-40-image.png)

我们之前docker配置了阿里云镜像，导致现在阿里云镜像把所有的Docker Hub请求都给拒绝了，所以需要把docker配置的`registry-mirrors`这行去掉.

2）验证cAdvisor的指标采集是否运行

curl http://localhost:8081/metrics

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-18-18-47-image.png)

3）修改Prometheus添加cAdvisor抓取配置

vim /opt/monitor/prometheus/config/prometheus.yml

在`scrape_configs`下新增Docker容器监控配置：

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-18-23-29-image.png)

保存后执行热加载

4）放行安全组8081

curl -X POST http://localhost:9090/-/reload

5）Grafana导入容器监控大盘

- Grafana → Dashboards → Import
- 输入大盘 ID：`14282` → Load
- 选择 Prometheus 数据源 → Import
- 导入后即可看到所有容器的 CPU、内存、网络、磁盘 IO 监控，支持按节点、按容器筛选。

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-18-30-45-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-18-41-10-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-18-41-20-image.png)

三、模块2：Jenkins流水线监控

由于jenkins原生没有Prometheus的指标采集，且版本太低导致无法安装metrics插件，最后在github找到开源的jenkins_exporter。

1）新建目录&进入到目录

mkdir -p /root/jenkins-exporter && cd /root/jenkins-exporter

2）拉取github的jenkins export文件

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-20-14-46-image.png)

3）制作镜像

docker build -t my-jenkins-exporter:v1 .

4）启动容器

docker run -d \
 --name my-jenkins-exporter \
 -p 8888:8888 \
 -e URL=http://47.86.224.185:8080 \
 -e USER=admin \
 -e PASSWORD=Aa@123ljf \
 my-jenkins-exporter:v1

5）安全组开放8888端口

6）本地测试

curl http://localhost:8888/metrics

7）修改Prometheus抓取配置

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-20-33-17-image.png)

8）浏览器访问prometheus

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-20-32-42-image.png)

8）grafana手动导入jenkins监控大盘

服务器上传json文件到桌面

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-20-44-39-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-20-44-55-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-20-45-17-image.png)

grafana没有数据，但是Prometheus已经采集到指标了。

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-23-40-21-image.png)

看板的查询必须和你实际采集的指标一一对应

所以要修改grafana的指标

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-23-42-14-image.png)

jenkins_build_duration

四、模块三：Spring Boot 应用监控

通过 Spring Boot 官方 Actuator 组件暴露应用指标，无需额外部署 Exporter。

1）修改项目添加 Actuator 依赖

修改你`springboot-demo`项目的`pom.xml`，在`dependencies`下新增：

<!-- Spring Boot Actuator 监控端点 -->

<!-- Spring Boot Actuator 监控端点 -->

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-23-50-14-image.png)

2）修改应用配置开启监控端点

修改`application.properties`，新增以下配置：

    开启所有监控端点 

    management.endpoints.web.exposure.include=* 

    开启Prometheus指标 

    management.endpoint.prometheus.enabled=true

    暴露应用名称标签     management.metrics.tags.application=${spring.application.name:springboot-demo}

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-23-52-33-image.png)

3）提交代码触发CICD，自动构建新版本并部署到生产服务器

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-23-54-22-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-23-56-13-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-23-56-59-image.png)

4）验证应用指标

在生产服务器执行 curl http://localhost:80/actuator/prometheus

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-20-23-56-41-image.png)

5）修改Prometheus配置添加应用监控抓取

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-00-05-42-image.png)

保存后执行热加载或重启容器

6）grafana导入应用监控大盘

Import 输入大盘 ID：`12900` → Load

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-00-07-24-image.png)

五、模块4：Harbor 镜像仓库监控

Harbor 自带 Prometheus 指标支持，无需额外部署 Exporter，只需开启配置即可。

1）修改 Harbor 配置开启监控

在 Harbor 服务器 (192.168.1.101) 上执行：

cd /usr/local/harbor
vim harbor.yml

2）在配置文件最底部新增：

开启Prometheus监控

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-00-15-07-image.png)

3）重启 Harbor 生效配置

重新加载配置并重启Harbor

 ./prepare

 docker-compose down 

docker-compose up -d

4）验证 Harbor 指标

curl http://localhost:9090/metrics

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-00-18-42-image.png)

5）修改Prometheus配置添加抓取Harbor指标

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-00-23-58-image.png)

保存后执行热加载

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-00-24-56-image.png)

6）Grafana导入harbor监控大盘

Import 输入大盘 ID：`14075` → Load

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-00-29-15-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-00-29-36-image.png)

.

.

.

# 第四阶段：Alertmanager 告警系统配

一、部署Alertmanager告警管理器

1）创建Alertmanager配置目录

进入监控根目录 

cd /opt/monitor

创建Alertmanager配置目录 

mkdir -p alertmanager/{config,data}

赋予权限 

chmod 777 alertmanager/data

2）编写Alertmanager核心配置文件

vim alertmanager/config/alertmanager.yml

SMTP授权码：zlmsdcayyasvbfbg

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-17-27-20-image.png)

3）修改docker-compose.yml，在services新增Alertmanager配置：

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-09-18-36-image.png)

4）启动Alertmanager服务

docker-compose up -d alertmanager

查看运行状态

docker logs -f alertmanager

安全组放行9093

验证Web UI：浏览器访问 http://47.86.224.185:9093 可正常打开

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-09-19-32-image.png)

二、配置Prometheus对接Alertmanager

1）编辑`/opt/monitor/prometheus/config/prometheus.yml`，添加 Alertmanager 对接配置：

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-14-36-31-image.png)

2）创建告警规则目录

mkdir -p /opt/monitor/prometheus/config/rules

3）热加载Prometheus

curl -X POST http://localhost:9090/-/reload

三、编写全链路核心告警规则

分 5 个模块编写告警规则，覆盖项目的所有核心场景，所有规则文件都放在`rules`目录下。

1）编写服务器基础告警规则

vim /opt/monitor/prometheus/config/rules/node-rules.yml

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-16-52-12-image.png)

2）编写jenkins流水线告警规则（因为用的是开源的jenkins-exporter）所以要根据暴露的指标进行监控，访问jenkins-exporter服务，47.86.224.185:8888/metrics

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-14-59-41-image.png)

基于指标进行监控

vim /opt/monitor/prometheus/config/rules/jenkins-rules.yml

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-15-01-59-image.png)

3）业务应用告警规则

vim /opt/monitor/prometheus/config/rules/app-rules.yml

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-16-57-45-image.png)

4）Harbor仓库告警规则

vim /opt/monitor/prometheus/config/rules/harbor-rules.yml

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-16-55-52-image.png)

5）重启容器加载配置

docker compose restart prometheus alertmanager

6）查看告警规则加载状态

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-15-12-51-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-15-12-58-image.png)

没有加载上规则，分析原因：

这边Prometheus配置了alertmanager对接配置，让Prometheus去读取当前目录的rules/\*.yml。

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-15-13-59-image.png)

但是启动容器并没有挂载到rules这个目录，所以Prometheus就读取不到规则。

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-15-13-37-image.png)

改进后：

./prometheus/config/rules:/etc/prometheus/rules # 必须加这行！

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-15-17-16-image.png)

重启容器

docker compose restart prometheus

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-17-04-12-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-17-04-20-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-17-04-33-image.png)

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-17-04-41-image.png)

五、告警测试与验证

在生产服务器（47.86.238.223）执行 docker stop node_exporter

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-17-27-43-image.png)

<img src="file:///C:/Users/Lonliy/AppData/Roaming/marktext/images/2026-05-21-17-29-00-193d01910465c4c28bbdaa7526db2114.jpg" title="" alt="" width="274">

启动node_exporter恢复告警

docker start node_exporter

![](C:\Users\Lonliy\AppData\Roaming\marktext\images\2026-05-21-17-30-33-image.png)

六、端到端完整流程演示（以「服务器离线」为例）

1. **指标采集**：Prometheus 每 15 秒抓取一次 `node_exporter` 的 `/metrics` 指标
2. **指标异常**：`node_exporter` 进程停止，Prometheus 抓取失败，`up{job="node_exporter"}` 的值变成 `0`
3. **规则评估**：Prometheus 每 15 秒评估一次规则，发现 `up{job="node_exporter"} == 0` 条件满足，且持续了 10 秒
4. **告警生成**：Prometheus 生成一条告警，携带标签 `alertname=服务器离线`、`severity=critical`
5. **告警推送**：Prometheus 把这条告警推送给 `47.86.224.185:9093` 的 Alertmanager
6. **路由匹配**：Alertmanager 收到告警，匹配 `route` 配置，发现没有特殊路由，默认发给 `email-admin`
7. **邮件发送**：Alertmanager 用 `email-admin` 的配置，把告警信息填充到模板里，通过 QQ 邮箱发送给 `501149656@qq.com`
8. **告警恢复**：`node_exporter` 进程恢复，Prometheus 抓取成功，`up` 值变回 `1`，告警自动消除，Alertmanager 发送恢复邮件
