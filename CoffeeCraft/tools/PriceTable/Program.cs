using System;
using System.IO;
using System.Text;
using System.Text.Json;

namespace CoffeeCraft.Tools
{
    /// <summary>
    /// 把一组「一杯咖啡」的输入喂给 <see cref="Price"/>，输出分数与价格。
    ///
    /// stdin:  [{ "id":"A5-1", "roast":0, "grind":3, "grounded":true,
    ///            "dose":18.5, "water":93, "purityPct":99.9, "cafMl":3.1502, "share":0.45 }]
    /// stdout: [{ "id":"A5-1", "e":18.5, "cupTotal":134.11, "conc":0.13796,
    ///            "s1":1, "s2":1, "s3":0.975, "c":1, "q":99.25,
    ///            "plantMatter":16.1875, "materials":222.01,
    ///            "price":222, "recommendedWater":93 }]
    ///
    /// 这里**不写任何算式**：全部转给 Price / Balance，目的是让文档算例与游戏共用一份实现。
    /// </summary>
    internal static class Program
    {
        private static int Main()
        {
            string text;
            using (var stdin = new StreamReader(Console.OpenStandardInput(), new UTF8Encoding(false)))
            {
                text = stdin.ReadToEnd();
            }
            if (string.IsNullOrWhiteSpace(text))
            {
                Console.Error.WriteLine("stdin 里没有 JSON 用例");
                return 2;
            }

            try
            {
                using (JsonDocument input = JsonDocument.Parse(text))
                {
                    if (input.RootElement.ValueKind != JsonValueKind.Array)
                    {
                        Console.Error.WriteLine("用例必须是 JSON 数组");
                        return 2;
                    }

                    var output = new MemoryStream();
                    using (var writer = new Utf8JsonWriter(output))
                    {
                        writer.WriteStartArray();
                        foreach (JsonElement item in input.RootElement.EnumerateArray())
                        {
                            WriteCase(writer, item);
                        }
                        writer.WriteEndArray();
                    }
                    Console.Out.Write(Encoding.UTF8.GetString(output.ToArray()));
                    Console.Out.Write("\n");
                }
                return 0;
            }
            catch (Exception e)
            {
                Console.Error.WriteLine("PriceTable: " + e.GetType().Name + ": " + e.Message);
                return 2;
            }
        }

        private static void WriteCase(Utf8JsonWriter writer, JsonElement item)
        {
            int roast = GetInt(item, "roast", 0);
            int grind = GetInt(item, "grind", 0);
            bool grounded = GetBool(item, "grounded", true);
            float dose = GetFloat(item, "dose", 0f);
            float water = GetFloat(item, "water", 0f);
            float purityPct = GetFloat(item, "purityPct", 100f);
            float cafMl = GetFloat(item, "cafMl", 0f);
            float share = GetFloat(item, "share", 0.45f);

            float extracted = Math.Min(dose, water / Balance.WaterPerPulp);
            float cupTotal = share > 0f ? dose / share + water : dose + water;
            float s1 = Price.GrindScore(roast, grind, grounded);
            float s2 = Price.DoseScore(roast, extracted, grounded);
            float s3 = Price.WaterScore(purityPct / 100f);
            float factor = Price.ConcentrationFactor(dose, cupTotal);
            float quality = Price.Quality(s1, s2, s3, factor);
            float plantMatter = (1f - Balance.ExtractCaffeineYield) * extracted;
            float materials = Balance.PricePerPlantMatterMl * plantMatter
                + Balance.PricePerCaffeineMl * cafMl;
            int price = Price.Of(extracted, cafMl, quality);

            writer.WriteStartObject();
            writer.WriteString("id", GetString(item, "id"));
            writer.WriteNumber("e", extracted);
            writer.WriteNumber("cupTotal", cupTotal);
            writer.WriteNumber("conc", cupTotal > 0f ? dose / cupTotal : 0f);
            writer.WriteNumber("s1", s1);
            writer.WriteNumber("s2", s2);
            writer.WriteNumber("s3", s3);
            writer.WriteNumber("c", factor);
            writer.WriteNumber("q", quality);
            writer.WriteNumber("plantMatter", plantMatter);
            writer.WriteNumber("materials", materials);
            writer.WriteNumber("price", price);
            writer.WriteNumber("recommendedWater", Math.Ceiling(Balance.WaterPerPulp * dose));
            writer.WriteEndObject();
        }

        private static JsonElement Get(JsonElement item, string name)
        {
            JsonElement value;
            return item.TryGetProperty(name, out value) ? value : default(JsonElement);
        }

        private static string GetString(JsonElement item, string name)
        {
            JsonElement value = Get(item, name);
            return value.ValueKind == JsonValueKind.String ? value.GetString() : "";
        }

        private static int GetInt(JsonElement item, string name, int fallback)
        {
            JsonElement value = Get(item, name);
            return value.ValueKind == JsonValueKind.Number ? value.GetInt32() : fallback;
        }

        private static bool GetBool(JsonElement item, string name, bool fallback)
        {
            JsonElement value = Get(item, name);
            if (value.ValueKind == JsonValueKind.True)
            {
                return true;
            }
            return value.ValueKind == JsonValueKind.False ? false : fallback;
        }

        private static float GetFloat(JsonElement item, string name, float fallback)
        {
            JsonElement value = Get(item, name);
            return value.ValueKind == JsonValueKind.Number ? value.GetSingle() : fallback;
        }
    }
}
