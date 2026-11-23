"""
Management command to load exercise reference data.
Run: python manage.py load_exercises
"""

from django.core.management.base import BaseCommand
from django.db import transaction
from workouts.models import WorkoutExercise

EXERCISES = [
    # Cardio
    {'name': 'Running', 'category': 'cardio', 'difficulty': 'beginner', 'target_muscle_group': 'Full body', 'required_equipment': 'None', 'suitable_location': 'outdoors', 'estimated_duration_minutes': 20, 'description': 'Steady-pace running for cardiovascular fitness.'},
    {'name': 'Brisk Walking', 'category': 'cardio', 'difficulty': 'beginner', 'target_muscle_group': 'Legs', 'required_equipment': 'None', 'suitable_location': 'outdoors', 'estimated_duration_minutes': 30, 'description': 'Fast-paced walking to improve heart health.'},
    {'name': 'Jumping Jacks', 'category': 'cardio', 'difficulty': 'beginner', 'target_muscle_group': 'Full body', 'required_equipment': 'None', 'suitable_location': 'any', 'estimated_duration_minutes': 10, 'description': 'Classic cardio move alternating arms and legs.'},
    {'name': 'High Knees', 'category': 'cardio', 'difficulty': 'beginner', 'target_muscle_group': 'Legs, Core', 'required_equipment': 'None', 'suitable_location': 'any', 'estimated_duration_minutes': 10, 'description': 'Running in place with knees raised high.'},
    {'name': 'Burpees', 'category': 'cardio', 'difficulty': 'intermediate', 'target_muscle_group': 'Full body', 'required_equipment': 'None', 'suitable_location': 'any', 'estimated_duration_minutes': 10, 'description': 'Full body exercise combining squat, plank, and jump.'},
    {'name': 'Cycling', 'category': 'cardio', 'difficulty': 'beginner', 'target_muscle_group': 'Legs', 'required_equipment': 'Bicycle', 'suitable_location': 'outdoors', 'estimated_duration_minutes': 30, 'description': 'Cycling for endurance and leg strength.'},
    {'name': 'Skipping Rope', 'category': 'cardio', 'difficulty': 'intermediate', 'target_muscle_group': 'Full body', 'required_equipment': 'Skipping rope', 'suitable_location': 'any', 'estimated_duration_minutes': 15, 'description': 'Jump rope for cardio and coordination.'},
    {'name': 'Stair Climbing', 'category': 'cardio', 'difficulty': 'beginner', 'target_muscle_group': 'Legs, Glutes', 'required_equipment': 'None', 'suitable_location': 'any', 'estimated_duration_minutes': 15, 'description': 'Climbing stairs for leg strength and cardio.'},
    # Strength
    {'name': 'Push-ups', 'category': 'strength', 'difficulty': 'beginner', 'target_muscle_group': 'Chest, Arms', 'required_equipment': 'None', 'suitable_location': 'any', 'estimated_duration_minutes': 10, 'description': 'Classic bodyweight chest and arm exercise.'},
    {'name': 'Squats', 'category': 'strength', 'difficulty': 'beginner', 'target_muscle_group': 'Legs, Glutes', 'required_equipment': 'None', 'suitable_location': 'any', 'estimated_duration_minutes': 10, 'description': 'Bodyweight squat for lower body strength.'},
    {'name': 'Lunges', 'category': 'strength', 'difficulty': 'beginner', 'target_muscle_group': 'Legs, Glutes', 'required_equipment': 'None', 'suitable_location': 'any', 'estimated_duration_minutes': 10, 'description': 'Alternating leg lunges for balance and strength.'},
    {'name': 'Plank', 'category': 'strength', 'difficulty': 'beginner', 'target_muscle_group': 'Core', 'required_equipment': 'None', 'suitable_location': 'any', 'estimated_duration_minutes': 5, 'description': 'Isometric core hold for abdominal strength.'},
    {'name': 'Deadlift', 'category': 'strength', 'difficulty': 'advanced', 'target_muscle_group': 'Back, Legs', 'required_equipment': 'Barbell', 'suitable_location': 'gym', 'estimated_duration_minutes': 15, 'description': 'Compound lift for posterior chain.'},
    {'name': 'Bench Press', 'category': 'strength', 'difficulty': 'intermediate', 'target_muscle_group': 'Chest, Arms', 'required_equipment': 'Barbell, Bench', 'suitable_location': 'gym', 'estimated_duration_minutes': 15, 'description': 'Barbell press for chest development.'},
    {'name': 'Pull-ups', 'category': 'strength', 'difficulty': 'intermediate', 'target_muscle_group': 'Back, Arms', 'required_equipment': 'Pull-up bar', 'suitable_location': 'any', 'estimated_duration_minutes': 10, 'description': 'Upper body pulling exercise.'},
    {'name': 'Dumbbell Rows', 'category': 'strength', 'difficulty': 'intermediate', 'target_muscle_group': 'Back', 'required_equipment': 'Dumbbells', 'suitable_location': 'any', 'estimated_duration_minutes': 10, 'description': 'Single-arm row for back development.'},
    {'name': 'Shoulder Press', 'category': 'strength', 'difficulty': 'intermediate', 'target_muscle_group': 'Shoulders', 'required_equipment': 'Dumbbells', 'suitable_location': 'any', 'estimated_duration_minutes': 10, 'description': 'Overhead press for shoulder strength.'},
    {'name': 'Bicep Curls', 'category': 'strength', 'difficulty': 'beginner', 'target_muscle_group': 'Arms', 'required_equipment': 'Dumbbells', 'suitable_location': 'any', 'estimated_duration_minutes': 10, 'description': 'Isolation exercise for biceps.'},
    {'name': 'Tricep Dips', 'category': 'strength', 'difficulty': 'beginner', 'target_muscle_group': 'Arms', 'required_equipment': 'None', 'suitable_location': 'any', 'estimated_duration_minutes': 10, 'description': 'Bodyweight exercise for triceps using a chair or bench.'},
    # Flexibility
    {'name': 'Full Body Stretching', 'category': 'flexibility', 'difficulty': 'beginner', 'target_muscle_group': 'Full body', 'required_equipment': 'None', 'suitable_location': 'any', 'estimated_duration_minutes': 15, 'description': 'General flexibility routine.'},
    {'name': 'Yoga - Sun Salutation', 'category': 'flexibility', 'difficulty': 'beginner', 'target_muscle_group': 'Full body', 'required_equipment': 'Yoga mat', 'suitable_location': 'any', 'estimated_duration_minutes': 15, 'description': 'Classic yoga flow sequence (Surya Namaskar).'},
    {'name': 'Hamstring Stretch', 'category': 'flexibility', 'difficulty': 'beginner', 'target_muscle_group': 'Legs', 'required_equipment': 'None', 'suitable_location': 'any', 'estimated_duration_minutes': 5, 'description': 'Seated or standing hamstring stretch.'},
    {'name': 'Shoulder Stretch', 'category': 'flexibility', 'difficulty': 'beginner', 'target_muscle_group': 'Shoulders', 'required_equipment': 'None', 'suitable_location': 'any', 'estimated_duration_minutes': 5, 'description': 'Cross-body and overhead shoulder stretches.'},
    {'name': 'Hip Flexor Stretch', 'category': 'flexibility', 'difficulty': 'beginner', 'target_muscle_group': 'Hips', 'required_equipment': 'None', 'suitable_location': 'any', 'estimated_duration_minutes': 5, 'description': 'Kneeling lunge stretch for hip flexors.'},
    # HIIT
    {'name': 'Tabata Intervals', 'category': 'hiit', 'difficulty': 'intermediate', 'target_muscle_group': 'Full body', 'required_equipment': 'None', 'suitable_location': 'any', 'estimated_duration_minutes': 15, 'description': '20s work / 10s rest intervals for 4 minutes.'},
    {'name': 'Mountain Climbers', 'category': 'hiit', 'difficulty': 'intermediate', 'target_muscle_group': 'Core, Legs', 'required_equipment': 'None', 'suitable_location': 'any', 'estimated_duration_minutes': 10, 'description': 'High-intensity plank variation with leg drives.'},
    {'name': 'Box Jumps', 'category': 'hiit', 'difficulty': 'advanced', 'target_muscle_group': 'Legs', 'required_equipment': 'Box or platform', 'suitable_location': 'gym', 'estimated_duration_minutes': 10, 'description': 'Plyometric jump onto a raised platform.'},
    {'name': 'Kettlebell Swings', 'category': 'hiit', 'difficulty': 'intermediate', 'target_muscle_group': 'Full body', 'required_equipment': 'Kettlebell', 'suitable_location': 'any', 'estimated_duration_minutes': 10, 'description': 'Hip-hinge swing with kettlebell for power.'},
    {'name': 'Sprint Intervals', 'category': 'hiit', 'difficulty': 'advanced', 'target_muscle_group': 'Full body', 'required_equipment': 'None', 'suitable_location': 'outdoors', 'estimated_duration_minutes': 15, 'description': 'Alternating sprints and recovery jogs.'},
    {'name': 'Bodyweight Circuit', 'category': 'hiit', 'difficulty': 'beginner', 'target_muscle_group': 'Full body', 'required_equipment': 'None', 'suitable_location': 'any', 'estimated_duration_minutes': 20, 'description': 'Combination of squats, push-ups, and jumping jacks.'},
]


class Command(BaseCommand):
    help = 'Load exercise reference data into the database.'

    @transaction.atomic
    def handle(self, *args, **options):
        created_count = 0
        for ex_data in EXERCISES:
            _, created = WorkoutExercise.objects.get_or_create(
                name=ex_data['name'],
                defaults=ex_data,
            )
            if created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(f'Loaded {created_count} new exercises. Total: {WorkoutExercise.objects.count()}.'))
