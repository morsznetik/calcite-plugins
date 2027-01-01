import java.io.BufferedReader;
import java.io.InputStreamReader;

// Offline only. Run the installed client generator without a save or lighting updates.
public final class Reference extends fd {
    // Outlying chunks reached by fluids must not reseed the active population RNG.
    // This gives the same stream as loading that terrain before population.
    private final cl terrain;
    private Reference(long seed, int dimension) {
        super(null, "test", xa.a(dimension), seed);
        terrain = t.b();
    }
    @Override protected cl b() { return t.b(); }
    private final java.util.Map<Long,lm> chunks = new java.util.HashMap<>();
    private boolean generating;
    private static long key(int x, int z) { return ((long)x << 32) | (z & 0xffffffffL); }
    @Override public lm c(int x, int z) {
        long key = key(x,z);
        lm chunk = chunks.get(key);
        if (chunk == null) {
            generating = true;
            chunk = terrain.b(x,z);
            generating = false;
            chunks.put(key,chunk);
        }
        return chunk;
    }
    @Override public int d(int x, int z) {
        if (generating) return 0;
        return c(x >> 4,z >> 4).b(x & 15,z & 15);
    }
    private byte[] populated(int x, int z) {
        // Fix the independent tick RNG so liquid updates are reproducible.
        r.setSeed(s());
        chunks.clear();
        for (int i=x-1;i<=x+1;i++) for (int j=z-1;j<=z+1;j++) c(i,j);
        for (int i=x-1;i<=x;i++) for (int j=z-1;j<=z;j++) w().a(w(),i,j);
        return c(x,z).b;
    }
    @Override public void a(eb light, int x, int y, int z, int x2, int y2, int z2) {}

    // Additional per-chunk data, independent of Calcite's modern registry IDs.
    private void details(java.io.PrintStream out, int x, int z) throws Exception {
        lm chunk = c(x,z);
        out.write(chunk.e.a);
        biomes(out,x,z);
        var data = new java.io.DataOutputStream(out);
        for (int i=0;i<32768;i++) {
            int id = chunk.b[i];
            if (id!=52 && id!=54) continue;
            ow entity = chunk.d(i>>11,i&127,(i>>7)&15);
            data.writeShort(i);
            if (id==52) {
                cy spawner = (cy)entity;
                data.writeByte(switch(spawner.a()) {
                    case "Skeleton" -> 1;
                    case "Zombie" -> 2;
                    case "Spider" -> 3;
                    default -> throw new IllegalStateException(spawner.a());
                });
                data.writeShort(spawner.a);
            } else {
                js chest = (js)entity;
                data.writeByte(0);
                for (int slot=0;slot<27;slot++) {
                    iz item = chest.f_(slot);
                    data.writeShort(item==null ? 0 : item.c);
                    data.writeByte(item==null ? 0 : item.a);
                    data.writeByte(item==null ? 0 : item.i());
                }
            }
        }
        data.writeShort(65535);
    }

    // One world, one tick stream and overlapping writes across every chunk.
    private void region(java.io.PrintStream out, int x, int z, int width, int pad, boolean reverse) {
        chunks.clear();
        r.setSeed(s());
        for (int i=x-pad-1; i<=x+width+1; i++)
            for (int j=z-pad-1; j<=z+width+1; j++) c(i,j);
        for (int i=x-pad; i<x+width; i++)
            for (int j=z-pad; j<z+width; j++) {
                int last = width - pad - 1;
                w().a(w(), reverse ? 2*x+last-i : i, reverse ? 2*z+last-j : j);
            }
        for (int i=x; i<x+width; i++)
            for (int j=z; j<z+width; j++) out.write(c(i,j).b,0,32768);
    }

    private void biomes(java.io.PrintStream out, int x, int z) {
        kd[] biomes = a().a(x*16,z*16,16,16);
        var names = java.util.List.of("Rainforest","Seasonal Forest","Forest","Taiga",
            "Desert","Plains","Tundra","Swampland","Savanna","Shrubland");
        for (int i=0;i<256;i++) {
            int id = names.indexOf(biomes[i].n);
            if (id < 0) throw new IllegalStateException(biomes[i].n);
            out.write(id);
        }
    }

    public static void main(String[] args) throws Exception {
        var output = System.out;
        System.setOut(System.err);
        var input = new BufferedReader(new InputStreamReader(System.in));
        Reference world = null;
        for (String line; (line = input.readLine()) != null;) {
            String[] fields = line.split(" ");
            long seed = Long.parseLong(fields[0]);
            boolean nether = args.length > 0 && args[0].startsWith("nether");
            if (world == null || world.s() != seed) world = new Reference(seed, nether ? -1 : 0);
            int x = Integer.parseInt(fields[1]), z = Integer.parseInt(fields[2]);
            if (nether && args[0].equals("nether")) {
                world.r.setSeed(seed);
                world.chunks.clear();
                world.generating = true;
                int tx = Math.floorDiv(x,4)*4, tz = Math.floorDiv(z,4)*4;
                for (int i=tx-1;i<=tx+4;i++) for (int j=tz-1;j<=tz+4;j++)
                    world.chunks.put(key(i,j), world.w().b(i,j));
                world.generating = false;
                for (int i=tx-1;i<=tx+3;i++) for (int j=tz-1;j<=tz+3;j++)
                    world.w().a(world.w(),i,j);
                output.write(world.c(x,z).b);
            } else if (nether && args[0].equals("nether-base")) {
                world.generating = true;
                output.write(world.w().b(x,z).b);
            } else if (args.length > 0 && args[0].equals("biomes")) {
                world.biomes(output,x,z);
            } else if (args.length > 0 && args[0].equals("region")) {
                world.region(output,x,z,Integer.parseInt(fields[3]),Integer.parseInt(fields[4]),fields.length > 5 && fields[5].equals("reverse"));
            } else if (args.length > 0) {
                output.write(world.populated(x,z));
                if (args[0].equals("details")) world.details(output,x,z);
            }
            else {
                world.generating = true;
                output.write(world.w().b(x,z).b);
            }
        }
        output.flush();
    }
}
