import pandas as pd
from Bio import SeqIO
from Bio.Seq import Seq
import os
import re
import argparse
import sys

def build_strict_db(fasta_path, gtf_path, out_dir, db_name):
    print(f"1. 正在加载基因组 FASTA: {fasta_path}")
    # 使用 SeqIO.index 而不是 to_dict，可以显著减少内存占用，支持超大植物基因组
    try:
        genome = SeqIO.to_dict(SeqIO.parse(fasta_path, "fasta"))
    except ValueError as e:
        print("⚠️ 警告: FASTA 文件中存在重复的 ID，尝试使用索引模式加载...")
        genome = SeqIO.index(fasta_path, "fasta")

    # 预检：打印前几个染色体名称，帮助调试
    genome_keys = list(genome.keys())
    print(f"   -> 检测到 {len(genome)} 条序列。前5个名称: {genome_keys[:5]}")

    transcripts = {}
    print(f"2. 正在解析 GTF: {gtf_path}")
    
    skipped_chrom_mismatch = 0
    matched_lines = 0
    
    # 更健壮的正则：支持 transcript_id "ID"; 和 transcript_id ID; 两种写法
    tid_pattern = re.compile(r'transcript_id\s+"?([^";]+)"?')
    gid_pattern = re.compile(r'gene_id\s+"?([^";]+)"?')

    with open(gtf_path) as f:
        for line_num, line in enumerate(f):
            if line.startswith("#"): continue
            if not line.strip(): continue # 跳过空行
            
            parts = line.strip().split("\t")
            if len(parts) < 9: continue # 跳过格式错误的行

            if parts[2] not in ["exon", "CDS"]: continue
            
            chrom = parts[0]
            
            # --- 关键修复：染色体名称检查 ---
            if chrom not in genome:
                skipped_chrom_mismatch += 1
                # 只在第一次遇到错误时打印，避免刷屏
                if skipped_chrom_mismatch == 1:
                    print(f"⚠️ [严重警告] GTF中的染色体 '{chrom}' 在 FASTA 中找不到！(可能存在 chr 前缀差异)")
                    print(f"   FASTA 示例: {genome_keys[0]} vs GTF 示例: {chrom}")
                continue
            
            # 提取坐标
            start, end, strand = int(parts[3])-1, int(parts[4]), parts[6]
            attr = parts[8]

            # --- 关键修复：ID 提取 ---
            try:
                tid_match = tid_pattern.search(attr)
                gid_match = gid_pattern.search(attr)
                
                if not tid_match or not gid_match:
                    continue
                    
                tid = tid_match.group(1)
                gid = gid_match.group(1)
            except Exception:
                continue
            
            matched_lines += 1

            if tid not in transcripts:
                transcripts[tid] = {'chrom': chrom, 'exons': [], 'cds_raw': [], 'strand': strand, 'gene_id': gid}
            
            if parts[2] == "exon":
                transcripts[tid]['exons'].append((start, end))
            else:
                transcripts[tid]['cds_raw'].append((start, end))

    # --- 最终检查 ---
    print(f"   -> 解析完成。匹配到转录本数量: {len(transcripts)}")
    if skipped_chrom_mismatch > 0:
        print(f"❌ 警告: 有 {skipped_chrom_mismatch} 行因为染色体名称不匹配被跳过！请检查 FASTA 和 GTF 的头部是否一致。")
    
    if len(transcripts) == 0:
        print("❌ 错误: 未提取到任何转录本！请检查：")
        print("   1. 染色体名称是否对应 (chr1 vs 1)")
        print("   2. GTF 格式是否标准 (必须包含 transcript_id)")
        print("   3. 输入的是否是 GFF3 格式 (DeepGm6A 需要 GTF 格式)")
        sys.exit(1)

    print(f"3. 正在生成序列并保存数据库...")
    out_base = os.path.join(out_dir, db_name)
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)

    mature_data = []
    
    with open(out_base + ".fa", "w") as fa_out:
        for tid, info in transcripts.items():
            # 排序外显子
            exons = sorted(info['exons'], key=lambda x: x[0])
            if not exons: continue 

            # A. 建立坐标映射
            genome_to_transcript = {}
            splice_set = set()
            current_offset = 0
            seq_fragments = []
            exon_ranges = []
            
            # 获取染色体序列对象
            try:
                chrom_seq_obj = genome[info['chrom']].seq
            except KeyError:
                continue

            for s, e in exons:
                # 边界检查
                if e > len(chrom_seq_obj): continue 
                
                splice_set.add(current_offset)
                exon_ranges.append((s, e))
                seq_fragments.append(str(chrom_seq_obj[s:e]))
                for g_pos in range(s, e):
                    genome_to_transcript[g_pos] = current_offset + (g_pos - s)
                current_offset += (e - s)
            
            splice_set.add(current_offset)
            
            # B. 计算 CDS
            cds_set = set()
            t_len = current_offset
            
            if info['cds_raw']:
                all_cds_t_pos = []
                for cs, ce in info['cds_raw']:
                    for g_pos in range(cs, ce):
                        if g_pos in genome_to_transcript:
                            all_cds_t_pos.append(genome_to_transcript[g_pos])
                
                if all_cds_t_pos:
                    if info['strand'] == "+":
                        cds_set = {min(all_cds_t_pos), max(all_cds_t_pos)}
                    else:
                        flipped = [t_len - 1 - p for p in all_cds_t_pos]
                        cds_set = {min(flipped), max(flipped)}
            
            if not cds_set: cds_set = {0, 0}

            # C. 序列处理
            full_seq = "".join(seq_fragments)
            if info['strand'] == "-":
                full_seq = str(Seq(full_seq).reverse_complement())

            if len(full_seq) < 10: continue # 跳过过短序列

            fa_out.write(f">{tid}\n{full_seq}\n")
            
            mature_data.append({
                'index_id': tid,
                'id': info['gene_id'],
                'cds': cds_set,
                0: info['chrom'],
                6: info['strand'],
                'range': exon_ranges,
                'length': t_len,
                'splice': splice_set,
                'min': min([x[0] for x in exons]),
                'max': max([x[1] for x in exons]),
                'seq': full_seq.upper(),
                'emb': None
            })

    if not mature_data:
        print("❌ 错误: 生成的数据为空！")
        sys.exit(1)

    df = pd.DataFrame(mature_data).set_index('index_id')
    df.to_pickle(out_base + ".df")
    print(f"✅ 成功! 包含 {len(df)} 条转录本。")
    print(f"   -> 数据库: {out_base}.df")
    print(f"   -> 序列文件: {out_base}.fa")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--fasta", required=True, help="Genome FASTA file")
    parser.add_argument("--gtf", required=True, help="Annotation GTF file")
    parser.add_argument("--outdir", required=True, help="Output directory")
    parser.add_argument("--name", default="custom_db", help="Database name prefix")
    args = parser.parse_args()
    build_strict_db(args.fasta, args.gtf, args.outdir, args.name)