import numpy as np
import pandas as pd
from dataclasses import dataclass
from typing import List, Tuple, Optional
import copy


@dataclass
class TrafficSignalConfig:
    """
    交通信号灯配置类
    
    属性:
    intersection_id: 路口ID
    predicted_flows: 预测的交通流量数组（每个方向的流量）
    queue_lengths: 当前排队长度数组（每个方向的排队长度）
    current_time: 当前时间（用于时间相关的优化）
    min_green_time: 最小绿灯时间（秒）
    max_green_time: 最大绿灯时间（秒）
    yellow_time: 黄灯时间（秒）
    num_directions: 方向数量（默认4个方向：北、南、东、西）
    """
    intersection_id: str
    predicted_flows: np.ndarray
    queue_lengths: np.ndarray
    current_time: str
    min_green_time: int = 10
    max_green_time: int = 120
    yellow_time: int = 3
    num_directions: int = 4
    
    def __post_init__(self):
        # 确保数组是numpy数组
        self.predicted_flows = np.array(self.predicted_flows)
        self.queue_lengths = np.array(self.queue_lengths)
        
        # 验证数组长度
        if len(self.predicted_flows) != self.num_directions:
            raise ValueError(f"预测流量数组长度 ({len(self.predicted_flows)}) 应等于方向数量 ({self.num_directions})")
        
        if len(self.queue_lengths) != self.num_directions:
            raise ValueError(f"排队长度数组长度 ({len(self.queue_lengths)}) 应等于方向数量 ({self.num_directions})")


class GeneticAlgorithmOptimizer:
    """
    遗传算法优化器，用于优化交通信号灯配时
    
    编码方式：
    - 每个个体表示一个配时方案
    - 基因表示各个方向的绿灯时间
    - 例如：[30, 25, 35, 30] 表示四个方向的绿灯时间分别为30、25、35、30秒
    """
    
    def __init__(self, config: TrafficSignalConfig, 
                 population_size: int = 50,
                 generations: int = 100,
                 mutation_rate: float = 0.1,
                 crossover_rate: float = 0.7,
                 elite_count: int = 5):
        """
        初始化遗传算法优化器
        
        参数:
        config: 交通信号灯配置
        population_size: 种群大小
        generations: 迭代代数
        mutation_rate: 变异率
        crossover_rate: 交叉率
        elite_count: 精英个体数量
        """
        self.config = config
        self.population_size = population_size
        self.generations = generations
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.elite_count = elite_count
        
        # 基因范围（绿灯时间范围）
        self.gene_min = config.min_green_time
        self.gene_max = config.max_green_time
        
        # 基因数量（每个方向一个基因）
        self.num_genes = config.num_directions
    
    def initialize_population(self) -> List[np.ndarray]:
        """
        初始化种群
        
        返回:
        种群列表，每个元素是一个表示配时方案的数组
        """
        population = []
        
        for _ in range(self.population_size):
            # 随机生成每个方向的绿灯时间
            individual = np.random.randint(
                low=self.gene_min,
                high=self.gene_max + 1,
                size=self.num_genes
            )
            population.append(individual)
        
        return population
    
    def fitness_function(self, individual: np.ndarray) -> float:
        """
        适应度函数，评估配时方案的优劣
        
        适应度函数考虑以下因素：
        1. 排队长度最小化：减少车辆等待
        2. 流量最大化：提高通行效率
        3. 配时均衡：避免某个方向绿灯时间过长或过短
        4. 时间因素：高峰时段需要不同的配时策略
        
        参数:
        individual: 配时方案数组（各个方向的绿灯时间）
        
        返回:
        适应度值（越高越好）
        """
        green_times = individual
        yellow_time = self.config.yellow_time
        
        # 计算每个方向的通行能力
        # 通行能力 = 绿灯时间 / 周期长度 * 饱和流量
        cycle_length = np.sum(green_times) + self.num_genes * yellow_time
        
        # 计算每个方向的流量比例
        flow_proportions = self.config.predicted_flows / (np.sum(self.config.predicted_flows) + 1e-8)
        
        # 计算每个方向的绿灯时间比例
        green_proportions = green_times / (np.sum(green_times) + 1e-8)
        
        # 1. 流量匹配度：绿灯时间比例应与流量比例匹配
        flow_match_score = 1.0 - np.mean(np.abs(green_proportions - flow_proportions))
        
        # 2. 排队长度处理：排队越长的方向应获得更多绿灯时间
        queue_weights = self.config.queue_lengths / (np.sum(self.config.queue_lengths) + 1e-8)
        queue_match_score = 1.0 - np.mean(np.abs(green_proportions - queue_weights))
        
        # 3. 配时均衡度：避免极端的绿灯时间
        # 计算绿灯时间的变异系数
        green_std = np.std(green_times)
        green_mean = np.mean(green_times) + 1e-8
        balance_score = 1.0 - (green_std / green_mean)
        balance_score = max(0, balance_score)  # 确保非负
        
        # 4. 周期长度合理性：周期不宜过长或过短
        # 理想周期范围：60-180秒
        min_cycle = 60
        max_cycle = 180
        
        if min_cycle <= cycle_length <= max_cycle:
            cycle_score = 1.0
        elif cycle_length < min_cycle:
            cycle_score = cycle_length / min_cycle
        else:
            cycle_score = max_cycle / cycle_length
        
        # 5. 时间因素：根据当前时间调整权重
        # 解析当前时间
        try:
            hour = pd.to_datetime(self.config.current_time).hour
        except:
            hour = 12  # 默认中午
        
        # 判断是否为高峰时段
        is_morning_peak = 7 <= hour < 9
        is_evening_peak = 17 <= hour < 19
        
        # 高峰时段更注重流量匹配
        if is_morning_peak or is_evening_peak:
            weights = {
                'flow_match': 0.35,
                'queue_match': 0.30,
                'balance': 0.15,
                'cycle': 0.20
            }
        else:
            weights = {
                'flow_match': 0.25,
                'queue_match': 0.25,
                'balance': 0.25,
                'cycle': 0.25
            }
        
        # 计算综合适应度
        fitness = (
            weights['flow_match'] * flow_match_score +
            weights['queue_match'] * queue_match_score +
            weights['balance'] * balance_score +
            weights['cycle'] * cycle_score
        )
        
        # 确保适应度在[0, 1]范围内
        fitness = max(0, min(1, fitness))
        
        return fitness
    
    def calculate_objectives(self, individual: np.ndarray) -> dict:
        """
        计算多目标优化的各个目标值
        
        参数:
        individual: 配时方案数组
        
        返回:
        包含各个目标值的字典
        """
        green_times = individual
        yellow_time = self.config.yellow_time
        cycle_length = np.sum(green_times) + self.num_genes * yellow_time
        
        # 计算各个目标
        # 1. 平均排队长度（越小越好）
        avg_queue = np.mean(self.config.queue_lengths)
        
        # 2. 总通行能力（越大越好）
        # 假设饱和流量为1800辆/小时/车道
        saturation_flow = 1800
        total_capacity = np.sum(green_times) / cycle_length * saturation_flow * self.num_genes
        
        # 3. 配时均衡度（变异系数，越小越好）
        green_std = np.std(green_times)
        green_mean = np.mean(green_times) + 1e-8
        balance_cv = green_std / green_mean
        
        # 4. 周期长度（应在合理范围内）
        cycle_deviation = abs(cycle_length - 120)  # 理想周期120秒
        
        return {
            'green_times': green_times.tolist(),
            'cycle_length': float(cycle_length),
            'avg_queue_length': float(avg_queue),
            'total_capacity': float(total_capacity),
            'balance_cv': float(balance_cv),
            'cycle_deviation': float(cycle_deviation),
            'fitness': float(self.fitness_function(individual))
        }
    
    def selection(self, population: List[np.ndarray], fitness_scores: List[float]) -> List[np.ndarray]:
        """
        选择操作：使用轮盘赌选择法选择父代
        
        参数:
        population: 当前种群
        fitness_scores: 适应度分数列表
        
        返回:
        选择后的父代种群
        """
        # 确保适应度非负
        fitness_scores = np.array(fitness_scores)
        fitness_scores = np.maximum(fitness_scores, 0)
        
        # 计算选择概率
        total_fitness = np.sum(fitness_scores)
        if total_fitness == 0:
            # 如果所有适应度都是0，均匀选择
            selection_probs = np.ones(len(population)) / len(population)
        else:
            selection_probs = fitness_scores / total_fitness
        
        # 轮盘赌选择
        selected_indices = np.random.choice(
            len(population),
            size=len(population) - self.elite_count,
            p=selection_probs
        )
        
        # 保留精英个体
        elite_indices = np.argsort(fitness_scores)[-self.elite_count:]
        
        # 合并精英和选择的个体
        selected_population = []
        for idx in elite_indices:
            selected_population.append(copy.deepcopy(population[idx]))
        
        for idx in selected_indices:
            selected_population.append(copy.deepcopy(population[idx]))
        
        return selected_population
    
    def crossover(self, parent1: np.ndarray, parent2: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        交叉操作：使用两点交叉
        
        参数:
        parent1: 父代1
        parent2: 父代2
        
        返回:
        两个子代
        """
        if np.random.rand() > self.crossover_rate:
            # 不交叉，直接返回副本
            return copy.deepcopy(parent1), copy.deepcopy(parent2)
        
        # 选择两个交叉点
        if self.num_genes < 2:
            return copy.deepcopy(parent1), copy.deepcopy(parent2)
        
        crossover_points = sorted(np.random.choice(
            range(1, self.num_genes),
            size=2,
            replace=False
        ))
        
        # 执行交叉
        child1 = copy.deepcopy(parent1)
        child2 = copy.deepcopy(parent2)
        
        # 交换中间部分
        child1[crossover_points[0]:crossover_points[1]] = parent2[crossover_points[0]:crossover_points[1]]
        child2[crossover_points[0]:crossover_points[1]] = parent1[crossover_points[0]:crossover_points[1]]
        
        return child1, child2
    
    def mutation(self, individual: np.ndarray) -> np.ndarray:
        """
        变异操作：随机变异某个基因
        
        参数:
        individual: 个体
        
        返回:
        变异后的个体
        """
        mutated = copy.deepcopy(individual)
        
        for i in range(self.num_genes):
            if np.random.rand() < self.mutation_rate:
                # 随机变异这个基因
                # 可以是完全随机的新值，或者小范围的调整
                if np.random.rand() < 0.5:
                    # 完全随机
                    mutated[i] = np.random.randint(self.gene_min, self.gene_max + 1)
                else:
                    # 小范围调整（±10%）
                    adjustment = int(mutated[i] * 0.1)
                    adjustment = max(1, adjustment)
                    
                    if np.random.rand() < 0.5:
                        mutated[i] = min(self.gene_max, mutated[i] + adjustment)
                    else:
                        mutated[i] = max(self.gene_min, mutated[i] - adjustment)
        
        return mutated
    
    def optimize(self) -> Tuple[np.ndarray, List[float]]:
        """
        执行遗传算法优化
        
        返回:
        最优个体和适应度历史
        """
        # 初始化种群
        population = self.initialize_population()
        
        best_fitness_history = []
        best_individual = None
        best_fitness = -np.inf
        
        # 迭代进化
        for generation in range(self.generations):
            # 计算适应度
            fitness_scores = [self.fitness_function(ind) for ind in population]
            
            # 记录最优个体
            current_best_idx = np.argmax(fitness_scores)
            current_best_fitness = fitness_scores[current_best_idx]
            current_best_individual = population[current_best_idx]
            
            if current_best_fitness > best_fitness:
                best_fitness = current_best_fitness
                best_individual = copy.deepcopy(current_best_individual)
            
            best_fitness_history.append(best_fitness)
            
            # 打印进度
            if (generation + 1) % 10 == 0 or generation == 0:
                print(f"第 {generation + 1}/{self.generations} 代, 最优适应度: {best_fitness:.4f}")
            
            # 选择
            selected_population = self.selection(population, fitness_scores)
            
            # 交叉和变异
            new_population = []
            
            # 保留精英个体
            elite_indices = np.argsort(fitness_scores)[-self.elite_count:]
            for idx in elite_indices:
                new_population.append(copy.deepcopy(population[idx]))
            
            # 生成新个体
            while len(new_population) < self.population_size:
                # 随机选择两个父代
                parent_indices = np.random.choice(len(selected_population), size=2, replace=False)
                parent1 = selected_population[parent_indices[0]]
                parent2 = selected_population[parent_indices[1]]
                
                # 交叉
                child1, child2 = self.crossover(parent1, parent2)
                
                # 变异
                child1 = self.mutation(child1)
                child2 = self.mutation(child2)
                
                # 添加到新种群
                new_population.append(child1)
                if len(new_population) < self.population_size:
                    new_population.append(child2)
            
            # 更新种群
            population = new_population
        
        print(f"\n优化完成!")
        print(f"最优适应度: {best_fitness:.4f}")
        print(f"最优配时方案: {best_individual}")
        
        return best_individual, best_fitness_history
    
    def decode_solution(self, individual: np.ndarray) -> Tuple[int, int, int]:
        """
        解码解决方案为实际的信号灯配时
        
        参数:
        individual: 个体（绿灯时间数组）
        
        返回:
        (南北绿灯时间, 东西绿灯时间, 黄灯时间)
        """
        # 假设：
        # index 0: 北方向绿灯时间
        # index 1: 南方向绿灯时间
        # index 2: 东方向绿灯时间
        # index 3: 西方向绿灯时间
        
        # 南北方向通常使用相同的绿灯时间（取平均）
        north_south_green = int(np.mean([individual[0], individual[1]]))
        
        # 东西方向通常使用相同的绿灯时间（取平均）
        east_west_green = int(np.mean([individual[2], individual[3]]))
        
        # 黄灯时间
        yellow_time = self.config.yellow_time
        
        # 确保在合理范围内
        north_south_green = max(self.gene_min, min(self.gene_max, north_south_green))
        east_west_green = max(self.gene_min, min(self.gene_max, east_west_green))
        
        return north_south_green, east_west_green, yellow_time


def optimize_traffic_signal(predicted_flows: np.ndarray,
                             queue_lengths: np.ndarray,
                             intersection_id: str = 'default',
                             current_time: str = None,
                             **kwargs) -> dict:
    """
    便捷函数：优化单个路口的交通信号灯配时
    
    参数:
    predicted_flows: 预测流量数组
    queue_lengths: 排队长度数组
    intersection_id: 路口ID
    current_time: 当前时间
    **kwargs: 其他遗传算法参数
    
    返回:
    优化结果字典
    """
    if current_time is None:
        current_time = pd.Timestamp.now().strftime('%H:%M')
    
    # 创建配置
    config = TrafficSignalConfig(
        intersection_id=intersection_id,
        predicted_flows=predicted_flows,
        queue_lengths=queue_lengths,
        current_time=current_time
    )
    
    # 创建优化器
    optimizer = GeneticAlgorithmOptimizer(
        config=config,
        population_size=kwargs.get('population_size', 50),
        generations=kwargs.get('generations', 100),
        mutation_rate=kwargs.get('mutation_rate', 0.1),
        crossover_rate=kwargs.get('crossover_rate', 0.7),
        elite_count=kwargs.get('elite_count', 5)
    )
    
    # 执行优化
    best_individual, fitness_history = optimizer.optimize()
    
    # 解码解决方案
    decoded = optimizer.decode_solution(best_individual)
    
    # 计算详细目标值
    objectives = optimizer.calculate_objectives(best_individual)
    
    # 构建结果
    result = {
        'intersection_id': intersection_id,
        'current_time': current_time,
        'optimized_timing': {
            'north_south_green': decoded[0],
            'east_west_green': decoded[1],
            'yellow_time': decoded[2],
            'total_cycle': sum(decoded)
        },
        'predicted_flows': predicted_flows.tolist(),
        'queue_lengths': queue_lengths.tolist(),
        'objectives': objectives,
        'fitness_history': [float(f) for f in fitness_history],
        'best_fitness': float(fitness_history[-1])
    }
    
    return result


if __name__ == "__main__":
    # 测试遗传算法优化器
    print("测试遗传算法优化器...")
    
    # 创建模拟数据
    np.random.seed(42)
    
    # 模拟四个方向的预测流量（辆/小时）
    predicted_flows = np.array([1200, 1000, 800, 900])
    
    # 模拟当前排队长度（辆）
    queue_lengths = np.array([15, 12, 8, 10])
    
    # 测试优化
    print(f"\n输入参数:")
    print(f"  预测流量: {predicted_flows}")
    print(f"  排队长度: {queue_lengths}")
    
    result = optimize_traffic_signal(
        predicted_flows=predicted_flows,
        queue_lengths=queue_lengths,
        intersection_id='test_intersection',
        current_time='08:30',
        generations=50
    )
    
    print(f"\n优化结果:")
    print(f"  路口ID: {result['intersection_id']}")
    print(f"  当前时间: {result['current_time']}")
    print(f"  最优配时: {result['optimized_timing']}")
    print(f"  最优适应度: {result['best_fitness']:.4f}")
    print(f"  目标值: {result['objectives']}")
    
    print("\n遗传算法优化器测试完成!")
