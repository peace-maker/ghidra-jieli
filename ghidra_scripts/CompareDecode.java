// Compare Ghidra's pi32v2 decoding against a ground-truth list from JieLi's objdump.
// Args: <in.tsv (addr \t hex \t text)> <out.tsv>
// Output per instruction: addr, objdump len, ghidra len (0 = undecodable), hex, objdump text, ghidra text.
// @category JieLi
import ghidra.app.script.GhidraScript;
import ghidra.app.util.PseudoDisassembler;
import ghidra.app.util.PseudoInstruction;
import ghidra.program.model.address.Address;
import java.io.*;

public class CompareDecode extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        PseudoDisassembler pd = new PseudoDisassembler(currentProgram);
        int total = 0, bad = 0, mismatch = 0;
        try (BufferedReader in = new BufferedReader(new FileReader(args[0]));
             PrintWriter out = new PrintWriter(new FileWriter(args[1]))) {
            String line;
            while ((line = in.readLine()) != null) {
                String[] f = line.split("\t", 3);
                if (f.length < 3) continue;
                long off = Long.parseLong(f[0], 16);
                int olen = f[1].length() / 2;
                Address a = toAddr(off);
                if (!currentProgram.getMemory().contains(a)) continue;
                total++;
                int glen = 0;
                String gtxt = "";
                try {
                    PseudoInstruction ins = pd.disassemble(a);
                    if (ins != null) { glen = ins.getLength(); gtxt = ins.toString(); }
                } catch (Exception e) {
                    gtxt = "ERR " + e.getClass().getSimpleName();
                }
                if (glen == 0) bad++;
                else if (glen != olen) mismatch++;
                out.println(f[0] + "\t" + olen + "\t" + glen + "\t" + f[1] + "\t" + f[2] + "\t" + gtxt);
            }
        }
        println("CompareDecode: total " + total + ", undecodable " + bad + ", length mismatch " + mismatch);
    }
}
