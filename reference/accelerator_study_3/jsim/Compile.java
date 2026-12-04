import javax.tools.*;
public class Compile{public static void main(String[] a){JavaCompiler c=ToolProvider.getSystemJavaCompiler();System.exit(c.run(null,null,null,a));}}

