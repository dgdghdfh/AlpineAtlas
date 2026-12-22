import java.awt.image.BufferedImage;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;

/**
 * Offline compiler for fourteen generalized DEM excerpts. Usage: java BuildRelief.java tiles density_function/earth
 * Input names follow the Terrain Tiles Terrarium z-x-y.png scheme. No server-side downloads.
 */
public final class BuildRelief {
    record Area(String id, double lat, double lon, int x, int z, int core, int radius, int step,
                int sourceRadius, int datum) {}
    static final Area[] AREAS = {
        new Area("fuji",35.3606,138.7274,4200,-3800,1440,2640,40,13700,0),
        new Area("everest",27.9881,86.9250,10600,2300,1536,4992,64,26100,0),
        new Area("canyon",36.104,-112.094,-8900,1800,1600,2880,48,15100,0),
        new Area("yosemite",37.737,-119.590,-4600,-4000,1536,3072,48,15700,0),
        new Area("tuscany",43.076,11.618,3200,2800,1280,2240,64,11800,0),
        new Area("rhine",48.366,7.657,-3200,2800,1280,2240,64,11800,0),
        new Area("alps",45.8326,6.8653,-14500,-7500,1280,2160,48,10800,0),
        new Area("aconcagua",-32.6532,-70.0109,16500,-9000,1280,2240,48,11200,0),
        new Area("kilimanjaro",-3.0674,37.3556,-19500,-6500,1280,2240,48,11200,0),
        new Area("mauna_loa",19.475,-155.608,0,-20500,1280,2240,48,11200,0),
        new Area("guilin",25.2736,110.29,25000,-4000,1088,1920,48,9600,0),
        new Area("amazon",-3.119,-60.021,-24500,1000,1440,2400,48,12000,0),
        new Area("uluru",-25.3444,131.0369,-18500,12500,1280,2240,48,11200,0),
        new Area("southern_alps",-43.595,170.14,9500,21000,1280,2240,48,11200,0)
    };
    static final Set<String> LEGACY = Set.of("fuji","everest","canyon","yosemite","tuscany","rhine");
    static final Map<String, BufferedImage> tiles = new HashMap<>();
    static Path dir;
    static final int PIXELS=2048*256;
    static double pixel(int x,int y) throws IOException {
        String path = "11-"+(x>>8)+"-"+(y>>8)+".png";
        BufferedImage image = tiles.get(path);
        if(image==null) {
            image=ImageIO.read(dir.resolve(path).toFile());
            if(image==null || image.getWidth()!=256 || image.getHeight()!=256)throw new IOException(path);
            tiles.put(path,image);
        }
        return (image.getRGB(x&255,y&255)&0xffffff)/256.0-32768;
    }
    static double height(Area a, double x, double z) throws IOException {
        // The circular mask reaches zero within the downloaded area. Extra spline knots
        // are only there to interpolate across the last partially occupied grid cells.
        double r=Math.hypot(x,z);
        double max=a.sourceRadius/5.0;
        if(r>max) { x*=max/r; z*=max/r; }
        double lat=Math.toRadians(a.lat);
        double mpp=Math.cos(lat)*40075016.686/PIXELS;
        double px=(a.lon+180)/360*PIXELS-.5+x*5/mpp;
        double py=(1-Math.log(Math.tan(Math.PI*.25+lat*.5))/Math.PI)*.5*PIXELS-.5+z*5/mpp;
        int ix=(int)Math.floor(px), iy=(int)Math.floor(py);
        double u=px-ix, v=py-iy;
        return ((pixel(ix,iy)*(1-u)+pixel(ix+1,iy)*u)*(1-v)
              +(pixel(ix,iy+1)*(1-u)+pixel(ix+1,iy+1)*u)*v-a.datum)/5;
    }
    static double slope(double prev, double curr, double next, int step) {
        double l=curr-prev,r=next-curr;
        return l*r<=0 ? 0 : 2*l*r/((l+r)*step);
    }
    static double round(double v,int factor) {return Math.rint(v*factor)/factor;}
    static String coord(String axis){
        return "{\"coordinate\":\"alpineatlas:earth/"+axis+"\",\"points\":[";
    }
    static String point(int location, String value, double derivative) {
        return "{\"location\":"+location+",\"value\":"+value+",\"derivative\":"+round(derivative,10000)+"}";
    }
    static String ref(String value) { return "\""+value+"\""; }
    static String binary(String type, String left, String right) {
        return "{\"type\":\"minecraft:"+type+"\",\"left\":"+left+",\"right\":"+right+"}";
    }
    static String unary(String type, String input) {
        return "{\"type\":\"minecraft:"+type+"\",\"input\":"+input+"}";
    }
    static String clamp(String input, String min, String max) {
        return "{\"type\":\"minecraft:clamp\",\"input\":"+input+",\"min\":"+min+",\"max\":"+max+"}";
    }
    static String siteBlend(Area a) {
        String dx=binary("mul",binary("sub",ref("alpineatlas:earth/x"),Integer.toString(a.x)),
                Double.toString(1.0/a.radius));
        String dz=binary("mul",binary("sub",ref("alpineatlas:earth/z"),Integer.toString(a.z)),
                Double.toString(1.0/a.radius));
        String distance=unary("sqrt",binary("add",unary("square",dx),unary("square",dz)));
        double core=(double)a.core/a.radius;
        String fade=clamp(binary("mul",binary("sub",distance,Double.toString(core)),
                Double.toString(1.0/(1.0-core))),"0","1");
        String rough=clamp(binary("add",binary("mul",ref("alpineatlas:spurs"),"0.8"),
                binary("mul",ref("alpineatlas:hills"),"0.46")),"-0.82","0.82");
        String coordinate=binary("add",fade,binary("mul",binary("mul",fade,binary("sub","1",fade)),rough));
        return "{\"type\":\"minecraft:cache\",\"input\":{\"type\":\"minecraft:spline\",\"spline\":{\"coordinate\":"
                +coordinate+",\"points\":[{\"location\":0,\"value\":1,\"derivative\":0},"
                +"{\"location\":1,\"value\":0,\"derivative\":0}]}}}\n";
    }
    static String siteField(Area a) {
        return binary("add",ref("alpineatlas:earth/"+a.id),
                binary("mul",ref("alpineatlas:detail"),"2.8"));
    }
    static String terrainRouter() {
        String field=ref("alpineatlas:terrain_relief_base");
        for(Area a:AREAS)if(!LEGACY.contains(a.id))
            field="{\"type\":\"minecraft:lerp\",\"alpha\":\"alpineatlas:earth/"+a.id
                    +"_blend\",\"first\":"+field+",\"second\":"+siteField(a)+"}";
        return "{\"type\":\"minecraft:cache\",\"input\":{\"type\":\"minecraft:clamp\",\"input\":"
                +field+",\"min\":-108,\"max\":1800}}\n";
    }
    public static void main(String[] args) throws IOException {
        dir=Path.of(args[0]);
        Path out=Files.createDirectories(Path.of(args[1]));
        for(Area a:AREAS) {
            int n=a.radius/a.step;
            double min=1e6,max=-1e6;
            int sx=0,sz=0;
            String zAxis=LEGACY.contains(a.id)?"z_"+a.id:"z";
            var rows=new StringJoiner(",\n","{\"type\":\"minecraft:spline\",\"spline\":"+coord(zAxis)+"\n","\n]}}\n");
            for(int z=-n;z<=n;z++) {
                var cols=new StringJoiner(",",coord("x"),"]}");
                int reach=Math.min(n,2+(int)Math.ceil(Math.sqrt(n*n-z*z)));
                double[] h=new double[reach*2+1];
                for(int x=-reach;x<=reach;x++) {
                    double value=height(a,x*a.step,z*a.step);
                    if(a.id.equals("everest") && z==0 && x==0)value=8848.86/5;
                    if(a.id.equals("fuji") && x*x+z*z<=4) {
                        value-=Math.max(0,39-19*Math.hypot(x,z)); // small crater
                    }
                    h[x+reach]=round(value,10);
                    if(x*x+z*z<=Math.pow((double)a.core/a.step,2)){
                        if(value>max){max=value;sx=x;sz=z;}
                        min=Math.min(min,value);
                    }
                }
                for(int j=0;j<h.length;j++) {
                    double d=(j==0||j==h.length-1)?0:slope(h[j-1],h[j],h[j+1],a.step);
                    cols.add(point(a.x+(j-reach)*a.step,Double.toString(h[j]),d));
                }
                rows.add(point(a.z+z*a.step,cols.toString(),0));
            }
            Files.writeString(out.resolve(a.id+".json"),rows.toString());
            if(!LEGACY.contains(a.id))Files.writeString(out.resolve(a.id+"_blend.json"),siteBlend(a));
            System.out.printf(Locale.ROOT,"%s center %.1f, core min %.1f max %.1f at %d %d%n",
                a.id,95+height(a,0,0),95+min,95+max,a.x+sx*a.step,a.z+sz*a.step);
        }
        Files.writeString(out.getParent().resolve("terrain_relief.json"),terrainRouter());
        System.out.println("Used tiles: "+new TreeSet<>(tiles.keySet()));
    }
}
