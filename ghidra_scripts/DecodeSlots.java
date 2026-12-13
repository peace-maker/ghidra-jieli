// Decode one instruction at every <stride>-byte slot of the program. Args: <out.tsv> <stride>
// Output: addr(hex) \t length (0 = undecodable) \t text
// @category JieLi
import ghidra.app.script.GhidraScript;
import ghidra.app.util.PseudoDisassembler;
import ghidra.app.util.PseudoInstruction;
import ghidra.program.model.address.Address;
import ghidra.program.model.mem.MemoryBlock;
import java.io.*;

public class DecodeSlots extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        int stride = Integer.parseInt(args[1]);
        PseudoDisassembler pd = new PseudoDisassembler(currentProgram);
        MemoryBlock b = currentProgram.getMemory().getBlocks()[0];
        long start = b.getStart().getOffset(), end = b.getEnd().getOffset();
        int bad = 0, n = 0;
        try (PrintWriter out = new PrintWriter(new FileWriter(args[0]))) {
            for (long off = start; off + stride - 1 <= end; off += stride) {
                Address a = toAddr(off);
                int len = 0; String txt = "";
                try {
                    PseudoInstruction ins = pd.disassemble(a);
                    if (ins != null) { len = ins.getLength(); txt = ins.toString(); }
                } catch (Exception e) { txt = "ERR " + e.getClass().getSimpleName(); }
                if (len == 0) bad++;
                n++;
                out.println(Long.toHexString(off) + "\t" + len + "\t" + txt);
            }
        }
        println("DecodeSlots: " + n + " slots, undecodable " + bad);
    }
}
