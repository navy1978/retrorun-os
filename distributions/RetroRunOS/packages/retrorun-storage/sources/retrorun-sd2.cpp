// SPDX-License-Identifier: GPL-2.0-or-later
// On-demand SD2 discovery/preparation. No caller-supplied device path, shell,
// formatting at discovery, boot-card formatting or forced unmount.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
#include <cerrno>
#include <csignal>
#include <fcntl.h>
#include <poll.h>
#include <unistd.h>
#include <sys/file.h>
#include <sys/ioctl.h>
#include <sys/mount.h>
#include <sys/stat.h>
#include <sys/sysmacros.h>
#include <sys/wait.h>
#include <linux/fs.h>
namespace sd2 {
namespace fs=std::filesystem;
struct Paths {
    fs::path dev="/dev",sys="/sys/class/block",proc="/proc";
    fs::path model="/proc/device-tree/model",blkid="/usr/sbin/blkid";
    fs::path lock="/run/retrorun-sd2.lock",mkfs="/usr/sbin/mkfs.exfat";
    fs::path roots="/storage/roms-sd2",systems="/usr/share/retrorun-os/systems.list";
};
struct Volume {std::string name,type,label;std::uint64_t sectors=0;};
struct Card {
    std::string device,cid,token,status="none",distro="Unknown",error;
    std::uint64_t sectors=0;
    unsigned major=0,minor=0;
    bool canFormat=false,canMount=false;
    std::vector<Volume> volumes;
    std::vector<fs::path> ownMounts;
};
struct Fd {int value=-1;explicit Fd(int n):value(n){}~Fd(){if(value>=0)close(value);}Fd(const Fd&)=delete;};
std::string read(const fs::path& path,std::size_t limit=4096){
    std::ifstream input(path,std::ios::binary);if(!input)return {};
    std::string value(limit+1,'\0');input.read(value.data(),value.size());value.resize(input.gcount());
    if(value.size()>limit)throw std::runtime_error("Oversized device property");
    while(!value.empty()&&(value.back()=='\n'||value.back()=='\r'||value.back()=='\0'))value.pop_back();
    return value;
}
bool digits(const std::string& s){return !s.empty()&&s.find_first_not_of("0123456789")==std::string::npos;}
bool diskName(const std::string& name){return name.rfind("mmcblk",0)==0&&digits(name.substr(6));}
bool hexCid(const std::string& cid){return cid.size()==32&&cid.find_first_not_of("0123456789abcdefABCDEF")==std::string::npos;}
bool partitionOf(const std::string& name,const std::string& disk){return name.rfind(disk+"p",0)==0&&digits(name.substr(disk.size()+1));}
std::uint64_t integer(const std::string& s){
    if(!digits(s))throw std::runtime_error("Invalid device size");
    std::size_t used=0;const auto n=std::stoull(s,&used);if(used!=s.size())throw std::runtime_error("Invalid device size");return n;
}
std::string command(const std::vector<std::string>& arguments,int& status,unsigned seconds=10){
    int pipes[2];if(pipe2(pipes,O_CLOEXEC|O_NONBLOCK))throw std::runtime_error("Cannot start storage request");
    pid_t pid=fork();if(pid<0){close(pipes[0]);close(pipes[1]);throw std::runtime_error("Cannot start storage request");}
    if(!pid){
        dup2(pipes[1],STDOUT_FILENO);close(pipes[0]);close(pipes[1]);
        int flags=fcntl(STDOUT_FILENO,F_GETFL);if(flags>=0)fcntl(STDOUT_FILENO,F_SETFL,flags&~O_NONBLOCK);
        const int null=open("/dev/null",O_WRONLY);if(null>=0){dup2(null,STDERR_FILENO);close(null);}
        std::vector<char*> argv;for(const auto& arg:arguments)argv.push_back(const_cast<char*>(arg.c_str()));argv.push_back(nullptr);
        execv(argv[0],argv.data());_exit(127);
    }
    close(pipes[1]);Fd input(pipes[0]);std::string output;bool exited=false,eof=false;int result=0;
    const auto deadline=std::chrono::steady_clock::now()+std::chrono::seconds(seconds);
    while(!exited||!eof){
        char data[4096];ssize_t n;
        while((n=::read(input.value,data,sizeof data))>0)if(output.size()<16384)output.append(data,std::min<std::size_t>(n,16384-output.size()));
        if(n==0)eof=true;
        if(!exited){const auto done=waitpid(pid,&result,WNOHANG);exited=done==pid;if(done<0&&errno!=EINTR){exited=true;result=-1;}}
        if(exited&&eof)break;
        if(std::chrono::steady_clock::now()>deadline){kill(pid,SIGKILL);while(waitpid(pid,&result,0)<0&&errno==EINTR){}throw std::runtime_error("Storage command timed out");}
        struct pollfd descriptor{input.value,POLLIN,0};poll(&descriptor,1,20);
    }
    status=WIFEXITED(result)?WEXITSTATUS(result):128;return output;
}
struct Signature {std::string type,table,label;};
Signature signature(const Paths& p,const fs::path& path){
    int status=0;const auto text=command({p.blkid.string(),"-p","-o","export",path.string()},status);
    if(status!=0&&status!=2)throw std::runtime_error("Cannot identify SD2 filesystem");
    Signature result;std::istringstream input(text);std::string line;
    while(std::getline(input,line)){
        if(line.rfind("TYPE=",0)==0)result.type=line.substr(5);
        if(line.rfind("PTTYPE=",0)==0)result.table=line.substr(7);
        if(line.rfind("LABEL=",0)==0)result.label=line.substr(6);
    }return result;
}
bool systemLabel(std::string label){
    for(auto& c:label)if(c>='a'&&c<='z')c-=32;
    return label=="BOOT"||label=="STORAGE"||label=="ROOTFS"||label=="ROOT"||label=="SYSTEM"||label=="RETRORUN"||label=="AMBRELEC";
}
bool supported(const std::string& type){return type=="exfat"||type=="ext4"||type=="vfat"||type=="ntfs";}
void node(const Paths& p,const std::string& name,unsigned& majorNumber,unsigned& minorNumber){
    const auto value=read(p.sys/name/"dev",64);const auto split=value.find(':');
    if(split==std::string::npos)throw std::runtime_error("Cannot identify block device");
    majorNumber=integer(value.substr(0,split));minorNumber=integer(value.substr(split+1));
    struct stat st{};if(lstat((p.dev/name).c_str(),&st))throw std::runtime_error("SD2 disappeared");
#ifdef RR_SD2_FIXTURES
    if(S_ISREG(st.st_mode))return;
#endif
    if(!S_ISBLK(st.st_mode)||major(st.st_rdev)!=majorNumber||minor(st.st_rdev)!=minorNumber)throw std::runtime_error("Invalid SD2 block device");
}
bool blankEdges(const Paths& p,const std::string& name){
    Fd fd(open((p.dev/name).c_str(),O_RDONLY|O_NONBLOCK|O_CLOEXEC|O_NOFOLLOW));if(fd.value<0)return false;
    const auto bytes=integer(read(p.sys/name/"size",64))*512;
    if(bytes<131072)return false;
    std::array<unsigned char,65536> data{};
    for(const auto offset:{std::uint64_t(0),bytes-data.size()}){
        const auto n=pread(fd.value,data.data(),data.size(),offset);if(n!=ssize_t(data.size()))return false;
        if(std::any_of(data.begin(),data.end(),[](unsigned char c){return c!=0&&c!=255;}))return false;
    }return true;
}
Card probe(const Paths& p){
    Card card;if(read(p.model,128)!="Anbernic RG351MP"){card.error="Unsupported dual-slot device";return card;}
    std::ifstream mounts(p.proc/"mounts");std::string line,boot,flash;
    while(std::getline(mounts,line)){
        std::istringstream row(line);std::string device,where,type;if(!(row>>device>>where>>type))continue;
        if(where=="/storage"&&type=="ext4")boot=fs::path(device).filename();
        if(where=="/flash"&&type=="vfat")flash=fs::path(device).filename();
    }
    if(boot.size()<3||boot.substr(boot.size()-2)!="p2")throw std::runtime_error("Cannot verify boot-card identity");
    const auto bootDisk=boot.substr(0,boot.size()-2);
    if(!diskName(bootDisk)||flash!=bootDisk+"p1")throw std::runtime_error("Boot-card identity mismatch");
    std::vector<std::string> disks;
    for(const auto& entry:fs::directory_iterator(p.sys)){
        const auto name=entry.path().filename().string();
        if(diskName(name)&&name!=bootDisk&&read(entry.path()/"device/type",16)=="SD")disks.push_back(name);
    }
    if(disks.empty())return card;
    if(disks.size()!=1)throw std::runtime_error("More than one secondary SD detected");
    const auto disk=disks.front();card.device=(p.dev/disk).string();card.cid=read(p.sys/disk/"device/cid",64);
    if(!hexCid(card.cid))throw std::runtime_error("Cannot verify SD2 identity");
    card.sectors=integer(read(p.sys/disk/"size",64));
    if(!card.sectors||card.sectors>UINT64_MAX/512)throw std::runtime_error("Invalid SD2 capacity");
    const bool writable=read(p.sys/disk/"ro",8)=="0";
    node(p,disk,card.major,card.minor);
    card.token=card.cid+"-"+std::to_string(card.sectors)+"-"+std::to_string(card.major)+"-"+std::to_string(card.minor);
    std::vector<std::string> names{disk};
    for(const auto& entry:fs::directory_iterator(p.sys))if(partitionOf(entry.path().filename(),disk))names.push_back(entry.path().filename());
    if(names.size()>33)throw std::runtime_error("Too many SD2 partitions");
    bool busy=false;
    for(const auto& name:names){
        unsigned ma=0,mi=0;node(p,name,ma,mi);
        const auto holders=p.sys/name/"holders";
        if(fs::exists(holders)&&fs::directory_iterator(holders)!=fs::directory_iterator{})busy=true;
        std::ifstream table(p.proc/"self/mountinfo");
        while(std::getline(table,line)){
            std::istringstream row(line);std::string a,b,device,root,where,options;row>>a>>b>>device>>root>>where>>options;
            if(device!=std::to_string(ma)+":"+std::to_string(mi))continue;
            if(where==(p.roots/card.cid).string()&&(','+options+',').find(",ro,")!=std::string::npos)card.ownMounts.push_back(where);
            else busy=true;
        }
        std::ifstream swaps(p.proc/"swaps");std::string swap;
        while(std::getline(swaps,line)){std::istringstream row(line);row>>swap;struct stat st{};if(stat(swap.c_str(),&st)==0&&S_ISBLK(st.st_mode)&&major(st.st_rdev)==ma&&minor(st.st_rdev)==mi)busy=true;}
    }
    bool amber=false,ark=false;
    const auto whole=signature(p,p.dev/disk);bool allBlank=whole.type.empty(),anySupported=supported(whole.type),anyKnown=!whole.type.empty();
    if(supported(whole.type))card.volumes.push_back({disk,whole.type,whole.label,card.sectors});
    if(names.size()==1)allBlank=allBlank&&whole.table.empty()&&blankEdges(p,disk);
    else{
        if(whole.table!="dos"&&whole.table!="gpt")allBlank=false;
        for(const auto& name:names)if(name!=disk){
            const auto sig=signature(p,p.dev/name);
            if(supported(sig.type)&&!systemLabel(sig.label))card.volumes.push_back({name,sig.type,sig.label,integer(read(p.sys/name/"size",64))});
            anyKnown=anyKnown||!sig.type.empty();anySupported=anySupported||supported(sig.type);
            allBlank=allBlank&&sig.type.empty()&&blankEdges(p,name);
            if(sig.label=="EASYROMS")ark=true;
            if(sig.label=="AMBRELEC"||sig.label=="AMBER"||sig.label=="AmberELEC")amber=true;
        }
    }
    card.distro=amber&&ark?"Mixed":amber?"AmberELEC":ark?"ArkOS":"Unknown";
    card.status=busy?"busy":allBlank?"blank":anySupported?"compatible":anyKnown?"unsupported":"unknown";
    card.canFormat=!busy&&writable&&card.sectors>=131072&&card.sectors<=UINT32_MAX;
    std::sort(card.volumes.begin(),card.volumes.end(),[](const auto& a,const auto& b){return a.name<b.name;});
    card.canMount=!busy&&!card.volumes.empty();return card;
}
void mountReadOnly(const Paths& p,const std::string& token,const std::string& number){
    if(!digits(number)||integer(number)>128)throw std::runtime_error("Invalid SD2 partition selection");
    const auto card=probe(p);if(card.token!=token||!card.canMount)throw std::runtime_error("SD2 changed or is already in use");
    const auto disk=fs::path(card.device).filename().string(),name=number=="0"?disk:disk+"p"+number;
    const auto volume=std::find_if(card.volumes.begin(),card.volumes.end(),[&](const auto& item){return item.name==name;});
    if(volume==card.volumes.end())throw std::runtime_error("Selected SD2 partition is unavailable");
    for(const auto& where:card.ownMounts)if(umount2(where.c_str(),0))throw std::runtime_error("SD2 partition is still in use");
    if(read(p.sys/disk/"device/cid",64)!=card.cid)throw std::runtime_error("SD2 changed before mounting");
    unsigned ma=0,mi=0;node(p,name,ma,mi);
    const auto root=p.roots/card.cid;fs::create_directories(root);
    if(volume->type=="ntfs"){
        int status=0;command({"/usr/bin/ntfs-3g","-o","ro,norecover,noatime,nodev,nosuid,noexec",(p.dev/name).string(),root.string()},status,20);
        if(status)throw std::runtime_error("NTFS could not be mounted without recovery");
    }else{
        const char* options=volume->type=="ext4"?"noload":volume->type=="vfat"||volume->type=="exfat"?"fmask=0133,dmask=0022":"";
        if(mount((p.dev/name).c_str(),root.c_str(),volume->type.c_str(),MS_RDONLY|MS_NODEV|MS_NOSUID|MS_NOEXEC|MS_NOATIME,options))throw std::runtime_error("Cannot mount the selected SD2 partition read-only");
    }
    if(read(p.sys/disk/"device/cid",64)!=card.cid){umount2(root.c_str(),0);throw std::runtime_error("SD2 changed while mounting");}
}
void checkedWrite(int fd,const void* data,std::size_t size,std::uint64_t offset){
    std::size_t used=0;while(used<size){const auto n=pwrite(fd,static_cast<const char*>(data)+used,size-used,offset+used);if(n<0&&errno==EINTR)continue;if(n<=0)throw std::runtime_error("Cannot write SD2 partition table");used+=n;}
}
std::array<unsigned char,512> partitionTable(std::uint64_t sectors){
    if(sectors<131072||sectors>UINT32_MAX)throw std::runtime_error("Invalid SD2 geometry");
    std::array<unsigned char,512> mbr{};auto* partition=mbr.data()+446;
    partition[1]=0xfe;partition[2]=0xff;partition[3]=0xff;partition[4]=7;partition[5]=0xfe;partition[6]=0xff;partition[7]=0xff;
    const std::uint32_t start=2048,count=sectors-start;
    for(unsigned i=0;i<4;++i){partition[8+i]=start>>(8*i);partition[12+i]=count>>(8*i);}mbr[510]=0x55;mbr[511]=0xaa;return mbr;
}
void writePartitionTable(int fd,std::uint64_t sectors){
    const auto bytes=sectors*512;const auto mbr=partitionTable(sectors);std::array<unsigned char,65536> zero{};
    for(std::uint64_t at=0;at<1048576;at+=zero.size()){
        checkedWrite(fd,zero.data(),zero.size(),at);checkedWrite(fd,zero.data(),zero.size(),bytes-1048576+at);
    }
    checkedWrite(fd,mbr.data(),mbr.size(),0);
    if(fsync(fd))throw std::runtime_error("Cannot flush SD2 partition table");
}
void formatPartition(int fd,const Paths& p){
    int status=0;command({p.mkfs.string(),"-n","GAMES_SD2","/proc/self/fd/"+std::to_string(fd)},status,120);
    if(status)throw std::runtime_error("Cannot format SD2 as exFAT");
    if(fsync(fd))throw std::runtime_error("Cannot flush SD2 filesystem");
}
void prepare(const Paths& p,const std::string& token){
    Fd lock(open(p.lock.c_str(),O_RDWR|O_CREAT|O_CLOEXEC|O_NOFOLLOW,0600));
    if(lock.value<0||flock(lock.value,LOCK_EX|LOCK_NB))throw std::runtime_error("SD2 preparation already running");
    auto card=probe(p);if(!card.canFormat||card.token!=token)throw std::runtime_error("SD2 changed or is in use; inspect and confirm again");
    // Refuse formatting while an emulator or media player owns storage.
    for(const auto& process:fs::directory_iterator(p.proc))if(digits(process.path().filename())){
        const auto name=read(process.path()/"comm",128);
        if(name=="retrorun"||name=="retrorun-go2"||name=="retrorun-sdl2"||name=="mpv")throw std::runtime_error("Close games and media before preparing SD2");
    }
    for(const auto& where:card.ownMounts)if(umount2(where.c_str(),0))throw std::runtime_error("SD2 is in use; cannot unmount safely");
    card=probe(p);if(!card.canFormat||card.token!=token||!card.ownMounts.empty())throw std::runtime_error("SD2 changed before preparation");
    Fd disk(open(card.device.c_str(),O_RDWR|O_EXCL|O_CLOEXEC|O_NOFOLLOW));
    struct stat info{};std::uint64_t bytes=0;int logical=0;
    if(disk.value<0||fstat(disk.value,&info)||!S_ISBLK(info.st_mode)||major(info.st_rdev)!=card.major||minor(info.st_rdev)!=card.minor||
       ioctl(disk.value,BLKGETSIZE64,&bytes)||bytes!=card.sectors*512||ioctl(disk.value,BLKSSZGET,&logical)||logical!=512)
        throw std::runtime_error("Cannot exclusively verify SD2 for preparation");
    if(read(p.sys/fs::path(card.device).filename()/"device/cid",64)!=card.cid)
        throw std::runtime_error("SD2 changed before the first write");
    // Clear obsolete signatures only after identity, exclusive-open and confirmation checks.
    writePartitionTable(disk.value,card.sectors);
    if(ioctl(disk.value,BLKRRPART))throw std::runtime_error("Partition created; restart before continuing SD2 preparation");
    close(disk.value);disk.value=-1;
    const auto name=fs::path(card.device).filename().string(),partition=name+"p1";
    bool found=false;
    for(unsigned attempt=0;attempt<50;++attempt){if(fs::exists(p.sys/partition/"dev")){found=true;break;}usleep(100000);}
    if(!found)throw std::runtime_error("SD2 partition did not appear; restart before retrying");
    if(read(p.sys/name/"device/cid",64)!=card.cid||integer(read(p.sys/partition/"start",64))!=2048||integer(read(p.sys/partition/"size",64))!=card.sectors-2048)
        throw std::runtime_error("SD2 changed after partition creation");
    unsigned ma=0,mi=0;node(p,partition,ma,mi);
    Fd target(open((p.dev/partition).c_str(),O_RDWR|O_EXCL|O_NOFOLLOW));
    if(target.value<0||fstat(target.value,&info)||!S_ISBLK(info.st_mode)||major(info.st_rdev)!=ma||minor(info.st_rdev)!=mi)throw std::runtime_error("Cannot exclusively open SD2 partition");
    // mkfs opens this inherited descriptor through procfs, not a reusable /dev name.
    formatPartition(target.value,p);
    close(target.value);target.value=-1;
    const auto root=p.roots/card.cid;fs::create_directories(root);
    if(read(p.sys/name/"device/cid",64)!=card.cid)throw std::runtime_error("SD2 changed before mounting");
    if(mount((p.dev/partition).c_str(),root.c_str(),"exfat",MS_NODEV|MS_NOSUID|MS_NOEXEC|MS_NOATIME,"fmask=0133,dmask=0022"))throw std::runtime_error("Cannot mount prepared SD2");
    for(const auto& folder:{"bios","saves","screenshots","scripts","media"})fs::create_directories(root/folder);
    std::istringstream systems(read(p.systems,8192));std::string system;
    while(std::getline(systems,system)){
        if(system.empty()||system.find_first_not_of("abcdefghijklmnopqrstuvwxyz0123456789-_")!=std::string::npos)throw std::runtime_error("Invalid installed system directory list");
        fs::create_directories(root/system);fs::create_directories(root/"saves"/system);
        if(system=="dreamcast")fs::create_directories(root/"bios/dc");
    }
    std::ofstream marker(root/".retrorun-sd2");marker<<"RETRORUN-SD2-v1 "<<card.cid<<"\n";marker.close();if(!marker)throw std::runtime_error("Cannot finalize SD2 preparation");
    Fd mounted(open(root.c_str(),O_RDONLY|O_DIRECTORY|O_CLOEXEC));
    if(mounted.value<0||syncfs(mounted.value))throw std::runtime_error("Cannot flush prepared SD2");
}
std::string xml(std::string text){std::string escaped;for(char c:text){if(c=='&')escaped+="&amp;";else if(c=='<')escaped+="&lt;";else if(c=='\"')escaped+="&quot;";else if(static_cast<unsigned char>(c)>=32)escaped+=c;}return escaped;}
}
#ifndef RR_SD2_NO_MAIN
int main(int argc,char** argv){
    try{
        if(argc==2&&std::string(argv[1])=="--probe"){
            const auto card=sd2::probe({});std::cout<<"<result status=\""<<card.status<<"\" device=\""<<sd2::xml(card.device)<<"\" token=\""<<card.token<<"\" cid=\""<<card.cid<<"\" bytes=\""<<card.sectors*512<<"\" canFormat=\""<<(card.canFormat?"true":"false")<<"\" canMount=\""<<(card.canMount?"true":"false")<<"\" distro=\""<<card.distro<<"\" error=\""<<sd2::xml(card.error)<<"\">";
            for(const auto& volume:card.volumes){const auto disk=sd2::fs::path(card.device).filename().string();const auto number=volume.name==disk?"0":volume.name.substr(disk.size()+1);
                std::cout<<"<partition number=\""<<number<<"\" device=\""<<sd2::xml(volume.name)<<"\" type=\""<<volume.type<<"\" label=\""<<sd2::xml(volume.label)<<"\" bytes=\""<<volume.sectors*512<<"\"/>";}
            std::cout<<"</result>";return 0;
        }
        if(argc==4&&std::string(argv[1])=="--mount-read-only"){
            sd2::mountReadOnly({},argv[2],argv[3]);std::cout<<"<result mounted=\"true\"/>";return 0;
        }
        if(argc==3&&std::string(argv[1])=="--format"){
            // Existing logind inhibition prevents Power/suspend during the write.
            execl("/usr/bin/systemd-inhibit","systemd-inhibit","--what=sleep:shutdown","--mode=block","--who=RetroRun","--why=Preparing SD2","/usr/lib/retrorun-os/retrorun-sd2","--format-inhibited",argv[2],static_cast<char*>(nullptr));
            throw std::runtime_error("Cannot inhibit power actions during SD2 preparation");
        }
        if(argc==3&&std::string(argv[1])=="--format-inhibited"){
            sd2::prepare({},argv[2]);std::cout<<"<result prepared=\"true\"/>";return 0;
        }
        throw std::runtime_error("Invalid SD2 operation");
    }catch(const std::exception& error){std::cout<<"<result error=\""<<sd2::xml(error.what())<<"\"/>";return 1;}
}
#endif
